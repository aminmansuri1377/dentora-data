/**
 * Safe draft-only importer for the user's locally translated Crawler lessons.
 * It NEVER publishes content or updates existing editor-authored text.
 *
 * Usage (inside DentoraDeutsch):
 *   npx tsx scripts/import-pediatric-de.ts <output-pediatric-dentistry> --dry-run
 *   npx tsx scripts/import-pediatric-de.ts <output-pediatric-dentistry> --apply
 *   npx tsx scripts/import-pediatric-de.ts <translated-first-unit> --apply --partial
 */
import '../scripts/load-env';
import { readFile, readdir, copyFile, mkdir } from 'node:fs/promises';
import { resolve, join, basename } from 'node:path';
import { PrismaClient } from '@prisma/client';
import { PrismaPg } from '@prisma/adapter-pg';
import { databaseConfig } from '../src/server/database/config';

const FA = /[\u0600-\u06FF]/u;
const ASSET = /^[a-f0-9]{64}\.webp$/;
const SPECIALTY = 'specialty-acb216b542adab35';
const argv = process.argv.slice(2);
const input = argv.find((arg) => !arg.startsWith('--'));
const APPLY = argv.includes('--apply');
const PARTIAL = argv.includes('--partial');
if (!input) throw new Error('Gib den Pfad zum übersetzten output-pediatric-dentistry an.');
if (APPLY && argv.includes('--dry-run')) throw new Error('Choose either --dry-run or --apply');

const root = resolve(input);
const specialtyDir = join(root, SPECIALTY);

type Node = {
  tag: string;
  text?: string;
  src?: string;
  alt?: string;
  assetPath?: string;
  attributes?: Record<string, string>;
  children?: Node[];
};
type Option = { key: string; position: number; text: string };
type Step = {
  id: string;
  kind: 'theory' | 'question';
  questionType: 'single-choice' | 'letter-order' | 'true-false' | string;
  prompt: string;
  content: Node[];
  options: Option[];
  jumble?: { slotCount: number; tiles: { text: string }[] };
  answer: {
    explanation?: string;
    correctText?: string;
    correctOptionKeys?: string[];
    correctOptionTexts?: string[];
  };
};
type LessonSource = {
  id: string; title: string; chapterId: string; chapterTitle: string;
  chapterPosition: number; lessonPosition: number; sourceUrl?: string;
  steps: Step[];
};
type Catalog = { lessons: { id: string; title: string; chapterId: string; chapterTitle: string; chapterPosition: number }[] };

async function readJson<T>(path: string): Promise<T> {
  return JSON.parse(await readFile(path, 'utf8')) as T;
}
function checkText(text: string, label: string) {
  if (!text || FA.test(text)) throw new Error('Unübersetzter Text: ' + label);
}
function letters(word: string) { return Array.from(word.normalize('NFC')); }
function confirmLetter(step: Step) {
  const word = step.answer.correctText;
  if (!word || /\s/u.test(word)) throw new Error('Nicht eindeutiges Zielwort '+ step.id);
  const pieces = step.jumble?.tiles.map((t) => t.text) ?? [];
  if (step.jumble?.slotCount !== letters(word).length) throw new Error('Falsche Slot-Anzahl '+step.id);
  if (pieces.sort().join('') !== letters(word).sort().join('')) {
    throw new Error('Buchstabenbank stimmt nicht mit der deutschen Antwort überein '+step.id);
  }
  checkText(word,step.id+' Zielwort');
}
function correctKeys(step: Step) {
  const observed = step.answer.correctOptionKeys ?? [];
  const optionKeys = new Set(step.options.map((o) => o.key));
  if (observed.length !== 1 || !optionKeys.has(observed[0])) {
    throw new Error('Antwortschlüssel fehlt oder ist mehrdeutig bei '+step.id);
  }
  return observed[0];
}

async function inspect() {
  const catalog = await readJson<Catalog>(join(specialtyDir,'catalog.json'));
  if (PARTIAL) {
    if (!catalog.lessons.length || catalog.lessons.length >= 131)
      throw new Error('A partial import must contain 1–130 German lessons.');
  } else if (catalog.lessons.length !== 131) {
    throw new Error(`Expected all 131 lessons; got ${catalog.lessons.length}`);
  }
  // A translated partial package beyond the 5-lesson legacy unit must carry
  // a structure/QC manifest. This is NOT scientific approval.
  const partialReport = PARTIAL && catalog.lessons.length !== 5
    ? await readJson<{
        status: string; germanLessons: number; germanTheoryPages: number;
        germanQuestions: number; letterAnswerQuestions: number;
      }>(join(root, '_translation-audit', 'status.json'))
    : null;
  if (partialReport && (
    partialReport.status !== 'PARTIAL_TRANSLATION_NOT_FOR_PUBLICATION' ||
    partialReport.germanLessons !== catalog.lessons.length
  )) throw new Error('Missing or inconsistent translated-partial QC manifest.');
  if (!PARTIAL) {
    const report = await readJson<{textLocalizationComplete?:boolean;letterTasksValidated?:number}>(
      join(root,'_translation-audit','full-run.json'));
    if (!report.textLocalizationComplete || report.letterTasksValidated !== 106) {
      throw new Error('Unvollständige Lokalisierung / Buchstabenprüfung; Import verweigert.');
    }
  }
  const lessons:LessonSource[] = [];
  let questionCount=0,blockCount=0,lettersCount=0;
  for(const info of catalog.lessons) {
    const l = await readJson<LessonSource>(join(specialtyDir,'lessons',info.id,'lesson.json'));
    if (l.id !== info.id) throw new Error('Lesson ID mismatch '+info.id);
    checkText(l.title,l.id+' title');checkText(l.chapterTitle,l.id+' chapter');
    for(const s of l.steps) {
      if (s.kind==='theory') {
        const flat = JSON.stringify(s.content);
        if (FA.test(flat)) throw new Error('Untranslated lesson text '+l.id+' '+s.id);
        blockCount++;
      } else if(s.kind==='question') {
        questionCount++;
        checkText(s.prompt,s.id+' prompt');
        checkText(s.answer.explanation??'',s.id+' explanation');
        if(s.questionType==='letter-order') {confirmLetter(s);lettersCount++;}
        else {
          const correct = correctKeys(s);
          if(s.options.some(o=>FA.test(o.text)))throw new Error('Untranslated option '+s.id);
          if(!s.options.some(o=>o.key===correct))throw new Error('Wrong option key '+s.id);
        }
      } else throw new Error('Unexpected step type');
    }
    lessons.push(l);
  }
  console.log(JSON.stringify({mode:APPLY?'APPLY':'DRY_RUN',partial:PARTIAL,
    lessonCount:lessons.length,chapters:new Set(lessons.map(x=>x.chapterId)).size,
    theoryPages:blockCount,questions:questionCount,letterQuestions:lettersCount},null,2));
  if(!PARTIAL && (questionCount!==863 || blockCount!==213 || lettersCount!==106)) {
    throw new Error('Unexpected counts; import was aborted');
  }
  if (PARTIAL && catalog.lessons.length === 5 &&
      (questionCount !== 33 || blockCount !== 10 || lettersCount !== 2)) {
    throw new Error('Original 5-lesson unit count mismatch; import aborted');
  }
  if (partialReport && (
    partialReport.germanQuestions !== questionCount ||
    partialReport.germanTheoryPages !== blockCount ||
    partialReport.letterAnswerQuestions !== lettersCount
  )) throw new Error('Partial package counts mismatch; import aborted');
  return lessons;
}

async function copyAssets() {
  const assets=join(specialtyDir,'assets');
  const target=join(process.cwd(),'public','pediatric-assets');
  await mkdir(target,{recursive:true});
  for(const name of await readdir(assets)) {
    if(!ASSET.test(name)) throw new Error('Unexpected asset name: '+name);
    await copyFile(join(assets,name),join(target,name));
  }
}

async function importToPanel(lessons: LessonSource[]) {
  // Reuse existing Fachgebiet when available. Otherwise append a new unique position.
  const db=new PrismaClient({adapter:new PrismaPg(databaseConfig())});
  try {
    await copyAssets();
    let specialty=await db.specialty.findFirst({where:{title:'Kinderzahnheilkunde'}});
    if(!specialty){
      const aggregate=await db.specialty.aggregate({_max:{position:true}});
      specialty=await db.specialty.create({data:{slug:'kinderzahnheilkunde-de',
        title:'Kinderzahnheilkunde',description:'Deutschsprachige Fachtexte; redaktionelle Prüfung ausstehend',
        position:(aggregate._max.position??0)+1}});
    }
    const course=await db.course.upsert({where:{slug:'dentora-kinderzahnheilkunde-de'},
      create:{slug:'dentora-kinderzahnheilkunde-de',title:'Kinderzahnheilkunde',
        description:'Übersetzte Inhalte – fachliche Freigabe ausstehend',
        access:'PRO',status:'DRAFT',specialtyId:specialty.id},update:{}});
    if(course.status==='PUBLISHED') {
      throw new Error('Existing course is published; refusing to modify published content.');
    }
    for(const lesson of lessons) {
      const chapter=await db.chapter.upsert({where:{courseId_position:{courseId:course.id,position:lesson.chapterPosition}},
        create:{courseId:course.id,position:lesson.chapterPosition,title:lesson.chapterTitle},update:{}});
      const row=await db.lesson.upsert({where:{slug:'pediatric-de-'+lesson.id},
        create:{slug:'pediatric-de-'+lesson.id, title:lesson.title, position:lesson.lessonPosition,
          chapterId:chapter.id,status:'DRAFT',estimatedMinutes:5,freePreview:false},update:{}});
      if(row.chapterId!==chapter.id) throw new Error('Lesson belongs to another chapter '+lesson.id);
      let blockPosition=0,questionPosition=0;
      for(const step of lesson.steps){
        if(step.kind==='theory'){
          blockPosition++;
          const content=JSON.stringify({title:lesson.title,nodes:step.content});
          if(content.length>49950)throw new Error('Block too large for generic panel editor '+step.id);
          await db.lessonBlock.upsert({where:{lessonId_position:{lessonId:row.id,position:blockPosition}},
            create:{lessonId:row.id,position:blockPosition,kind:'STRUCTURED_AST',text:content,
              sourceUrl:lesson.sourceUrl??null},update:{}});
          continue;
        }
        questionPosition++;
        const type=step.questionType==='letter-order' ? 'LETTER_ORDER'
          : step.options.length===2 && step.options.some(x=>x.key==='true')
            && step.options.some(x=>x.key==='false') ? 'TRUE_FALSE' : 'SINGLE_CHOICE';
        const question=await db.question.upsert({where:{lessonId_position:{lessonId:row.id,position:questionPosition}},
          create:{lessonId:row.id,position:questionPosition,kind:type,
            prompt:step.prompt,explanation:step.answer.explanation??''},update:{}});
        if(type==='LETTER_ORDER'){
          await db.answerOption.upsert({where:{questionId_position:{questionId:question.id,position:1}},
            create:{questionId:question.id,position:1,text:step.answer.correctText!,isCorrect:true},update:{}});
        }else{
          const correct=correctKeys(step);
          for (const [i,option] of step.options.entries()){
            await db.answerOption.upsert({where:{questionId_position:{questionId:question.id,position:i+1}},
              create:{questionId:question.id,position:i+1,text:option.text,isCorrect:option.key===correct},update:{}});
          }
        }
      }
      console.log('DRAFT_IMPORTED '+lesson.id);
    }
    console.log('IMPORT_OK: Kurs bleibt DRAFT; Inhalte über /panel bearbeitbar. Nichts automatisch freigegeben.');
  }finally{await db.$disconnect();}
}

const parsed=await inspect();
if(APPLY)await importToPanel(parsed);
else console.log('No database writes (dry run).');
