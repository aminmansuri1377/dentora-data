"""Editorial topic routing, not claim verification or proof of original authorship.
Numbers after ':' are chapters in the explicitly linked edition, verified in the
publisher table of contents. No page/figure numbers are inferred from captions.
"""
PLAN={}
def put(sp,table):
 PLAN[sp]={}
 for ln in table.strip().splitlines():
  cid,refs=ln.strip().split(' ',1);PLAN[sp][cid]=refs.split()

put('endodontics','''
165 cohen:14
174 cohen:15 torabinejad:1
176 cohen:16,17 torabinejad:1
178 torabinejad:4 cohen:1
179 torabinejad:3 white-pharoah:9,15
181 cohen:1,5 ese-s3
182 malamed-la8:15,19 torabinejad:8
184 torabinejad:9 ada-pain
186 torabinejad:12 cohen:7
187 torabinejad:13 aae-dams
188 torabinejad:13 cohen:7
191 torabinejad:7,14
194 torabinejad:14 ese-s3
196 torabinejad:14 ese-s3
198 torabinejad:14
201 torabinejad:14 ese-s3
203 torabinejad:15
205 torabinejad:15 ese-s3
207 cohen:23 ese-restoration
209 torabinejad:17 cohen:26
211 cohen:24 aapd-vpt-permanent deep-caries-s3
213 torabinejad:10 cohen:12
214 cohen:12 torabinejad:10
216 torabinejad:11 iadt-fractures de-trauma
217 torabinejad:11 iadt-avulsion
219 cohen:22
221 cohen:18
222 torabinejad:18 cohen:20
224 torabinejad:19 ese-s3
226 torabinejad:20,21 ese-s3
228 cohen:13 torabinejad:22
230 cohen:25 carranza:49
232 cohen:5,27
''')
put('fixed-prosthodontics','''
252 rosenstiel:1
253 rosenstiel:2
254 rosenstiel:4
255 rosenstiel:2,4 shillingburg:3,4,5
256 rosenstiel:3
257 rosenstiel:3,13
258 rosenstiel:5 carranza:45,66
259 rosenstiel:6
260 rosenstiel:7
261 rosenstiel:9,10
262 rosenstiel:8
263 rosenstiel:11
264 rosenstiel:12 ese-restoration
265 rosenstiel:14 shillingburg:16
266 rosenstiel:14
267 rosenstiel:15
268 rosenstiel:16,17
269 rosenstiel:18
270 rosenstiel:19,22 phillips13:9,14
271 rosenstiel:20,27
272 rosenstiel:23
273 rosenstiel:24,25 phillips13:10
274 rosenstiel:26,28,29
275 rosenstiel:30,31
''')
put('implant-prosthetics','''
229 misch-prosthetics:5,6
231 misch-prosthetics:8
233 misch-prosthetics:10
234 misch-prosthetics:31
235 misch-prosthetics:9
236 misch-prosthetics:12
237 misch-prosthetics:11,14
238 misch-prosthetics:10 de-bruxism
239 misch-prosthetics:20,28
240 misch-prosthetics:19
241 misch-prosthetics:21
242 misch-contemporary:33
243 misch-prosthetics:23
244 misch-prosthetics:24,30
245 misch-prosthetics:22,29
246 misch-complications:15
247 misch-complications:16
248 misch-complications:16
249 misch-prosthetics:25,27 misch-complications:16
250 efp-periimplant de-periimplant misch-prosthetics:34
''')
put('implant-surgery','''
164 misch-contemporary:3,4,5
175 carranza:73 misch-contemporary:2,9
177 misch-contemporary:10
180 misch-contemporary:11,15 de-dvt
183 misch-contemporary:13,14
185 misch-contemporary:12,30
189 misch-contemporary:12,37
190 misch-contemporary:16,18,21
192 misch-contemporary:26
193 misch-contemporary:27
195 misch-contemporary:28
197 misch-contemporary:29,32 de-implant-timing
199 misch-contemporary:34
200 misch-contemporary:35
202 misch-contemporary:36
204 misch-contemporary:37
206 misch-contemporary:38,39
208 carranza:59,65,73
210 misch-complications:1,5
212 misch-complications:7
215 misch-complications:9
218 misch-complications:10,11
220 misch-complications:12,13
223 efp-periimplant de-periimplant misch-contemporary:41
225 efp-periimplant misch-contemporary:41
227 efp-periimplant de-periimplant misch-contemporary:42
''')
put('local-anesthesia','''
542 malamed-la8:1
544 malamed-la8:2
545 malamed-la8:12
508 malamed-la8:14
510 malamed-la8:14,19
513 malamed-la8:14
512 malamed-la8:14
511 malamed-la8:13
514 malamed-la8:13
515 malamed-la8:13
517 malamed-la8:13
516 malamed-la8:11
518 malamed-la8:15
520 malamed-la8:15,19 torabinejad:8
519 malamed-la8:16 aapd-local
521 malamed-la8:4
527 malamed-la8:4
524 malamed-la8:3
509 malamed-la8:2,4
525 malamed-la8:17
526 malamed-la8:17
528 malamed-la8:17
531 malamed-la8:17
535 malamed-la8:10
529 malamed-la8:18 asra-last
533 malamed-la8:18
536 malamed-la8:10,18
537 malamed-la8:5,8
538 malamed-la8:6,7
539 malamed-la8:9
546 malamed-la8:21,23
''')
put('oral-maxillofacial-radiology','''
276 white-pharoah:13
277 white-pharoah:13
278 white-pharoah:17
280 white-pharoah:18
283 white-pharoah:16
285 white-pharoah:20
288 white-pharoah:21
290 white-pharoah:19,27
292 white-pharoah:22
294 white-pharoah:23
296 white-pharoah:24
306 white-pharoah:25
308 white-pharoah:26
311 white-pharoah:28
313 white-pharoah:30
315 white-pharoah:29
318 white-pharoah:5,6
320 white-pharoah:6
322 white-pharoah:8
324 white-pharoah:7
327 white-pharoah:9 de-dvt
329 white-pharoah:9,15 de-dvt
331 white-pharoah:10,11,12
332 white-pharoah:31,32,33
333 white-pharoah:2
334 white-pharoah:3
335 white-pharoah:14
336 white-pharoah:15 de-dvt
337 white-pharoah:1
338 white-pharoah:1,3
339 white-pharoah:4
340 white-pharoah:3,15,16
''')
put('periodontics','''
51 carranza:4
52 carranza:4
53 carranza:4
54 carranza:13,29
55 carranza:10,24
56 carranza:10
57 carranza:8,11,12,14
58 carranza:23,25,40
59 carranza:5,21 perio-classification
60 carranza:38
61 carranza:39
62 carranza:40,41,42
63 carranza:15,16,19
64 carranza:17,30,69
65 carranza:32,35,65
66 carranza:50 efp-periodontitis
67 carranza:51,52 efp-periodontitis
68 carranza:43,53,54,55 efp-periodontitis
251 carranza:52,64 efp-periodontitis
69 carranza:56,59,60 efp-periodontitis
70 carranza:61,62
71 carranza:62,63
72 carranza:65,66
73 carranza:72,73,78,79,80
74 efp-periimplant de-periimplant
75 carranza:45,46,48 efp-stage4
76 carranza:25,26,28,67
77 carranza:70,71 efp-periodontitis
''')
put('pediatric-dentistry','''
78 mcdonald-avery:17,21
79 mcdonald-avery:17,18 aapd-behavior
80 mcdonald-avery:1,2
81 mcdonald-avery:4,20
150 mcdonald-avery:4,23
151 mcdonald-avery:3,6
152 mcdonald-avery:10
153 mcdonald-avery:10 eapd-fluoride
154 mcdonald-avery:11 de-sealants aapd-sdf
155 mcdonald-avery:8,9 eapd-fluoride
156 mcdonald-avery:12
157 mcdonald-avery:13
158 mcdonald-avery:12
159 mcdonald-avery:14 aapd-vpt-primary
160 mcdonald-avery:14 aapd-vpt-primary aapd-nonvital
161 mcdonald-avery:14 aapd-vpt-primary aapd-nonvital
162 mcdonald-avery:28 iadt-fractures
163 mcdonald-avery:28 iadt-primary
166 mcdonald-avery:14,28 iadt-fractures aapd-vpt-permanent
167 mcdonald-avery:28 iadt-fractures iadt-avulsion
168 mcdonald-avery:29
169 mcdonald-avery:5
170 mcdonald-avery:26,27 aapd-behavior
171 mcdonald-avery:23 proffit:11
172 mcdonald-avery:23 proffit:11,13
173 mcdonald-avery:20,23
''')
put('orthodontics','''
116 proffit:1
117 proffit:2,3,4
118 proffit:3,4
119 proffit:5
120 proffit:6
121 proffit:6
122 proffit:6
123 proffit:6 white-pharoah:7
124 proffit:7
125 proffit:8
126 proffit:9
127 proffit:10 phillips13:9
128 proffit:10 phillips13:6
129 proffit:9,10
130 proffit:11 mcdonald-avery:23
131 proffit:5,11
132 proffit:10,11
133 proffit:11,13
134 proffit:15
135 proffit:16
136 proffit:14,15,16
137 proffit:17
138 proffit:14
139 proffit:13
140 proffit:13,14
141 proffit:20 efp-stage4
142 proffit:22 hupp8:27
143 proffit:12
144 mcdonald-avery:24 hupp8:28
145 hupp8:32 little-falace:9
146 proffit:19 sr-retention
147 proffit:18,21
148 proffit:9,10
149 proffit:6,22
''')
put('oral-maxillofacial-surgery','''
279 hupp8:7
281 hupp8:8
282 hupp8:9
284 hupp8:11 ada-pain
286 hupp8:10
287 hupp8:10
289 hupp8:10
291 hupp8:10
293 hupp8:9,11
295 hupp8:9,11
297 hupp8:11 sdcep-anticoagulants
298 hupp8:9,18,31
299 hupp8:6 malamed-la8:2,4
300 malamed-la8:13,14
301 malamed-la8:17,18,19
302 hupp8:2,6
303 hupp8:16,17 de-odontogenic-infection
304 hupp8:16,17 de-odontogenic-infection
305 hupp8:16 de-odontogenic-infection ada-antibiotics
307 hupp8:1,16 esc-endocarditis aaos-joints
309 hupp8:20
310 hupp8:20
312 hupp8:21
314 hupp8:22,24 aaoms-mronj
316 hupp8:25 iadt-fractures de-trauma
317 hupp8:26
319 hupp8:18
321 hupp8:19
323 hupp8:13 torabinejad:21
326 hupp8:27,28
328 hupp8:31,32
330 hupp8:1,3,4,5
''')
put('isolation-rubber-dam','''
522 sturdevant:3 torabinejad:13
534 sturdevant:3
532 sturdevant:3
523 sturdevant:3
530 sturdevant:3
540 sturdevant:3
543 sturdevant:3 torabinejad:13
541 sturdevant:3,9
547 sturdevant:3 rosenstiel:14
548 torabinejad:13 aae-dams
549 mcdonald-avery:12
550 sturdevant:3
551 rosenstiel:14,30 shillingburg:16
552 cochrane-dam aae-dams
553 sturdevant:3 aae-dams
''')
put('restorative','''
342 sturdevant:2,4
341 sturdevant:3 cochrane-dam
344 sturdevant:9
345 sturdevant:9 de-composite
350 sturdevant:6 phillips13:6 de-composite
357 sturdevant:9 de-composite
354 sturdevant:7,8,9
356 sturdevant:6,13
343 sturdevant:11 phillips13:8 eu-amalgam
358 sturdevant:11 eu-amalgam
346 sturdevant:9 phillips13:7
349 sturdevant:2,9
355 deep-caries-s3 sturdevant:13
351 deep-caries-s3 sturdevant:13
347 ese-restoration cohen:23
359 cohen:1,4
353 rosenstiel:8,11 sturdevant:5
361 rosenstiel:8,15
366 rosenstiel:30 phillips13:6,7
352 rosenstiel:8,25 sr-veneers
348 sturdevant:10 cohen:26
363 sturdevant:10
364 sturdevant:8 rosenstiel:23
362 rosenstiel:23,25
365 sturdevant:2,4,9 ada-restorative
367 tooth-wear-consensus de-bruxism
368 cohen:22
369 sturdevant:3 rki-hygiene eu-amalgam
370 sturdevant:1,2
372 phillips13:3,4,5,6,7
360 sturdevant:5
371 sturdevant:2,4,9 de-composite
11 sturdevant:2 de-caries-prevention
14 sturdevant:1,2,6
22 sturdevant:5
''')
put('dental-emergencies-systemic-diseases','''
375 malamed-emergencies:5,6,7
377 malamed-emergencies:24 erc-firstaid
389 malamed-emergencies:27,28,30 erc-firstaid erc-bls
386 malamed-emergencies:17,21 erc-firstaid
391 malamed-emergencies:11 erc-firstaid
385 malamed-emergencies:13 erc-firstaid
390 malamed-emergencies:12
399 malamed-la8:18 asra-last
398 malamed-emergencies:19 little-falace:3 erc-firstaid
401 malamed-emergencies:8,18
400 malamed-emergencies:3 erc-firstaid erc-bls
402 little-falace:1
408 little-falace:3
407 little-falace:4,6
410 little-falace:5
411 little-falace:2 esc-endocarditis aaos-joints
409 little-falace:24 sdcep-anticoagulants
414 little-falace:25
416 little-falace:22,23
419 little-falace:26 aaoms-mronj
417 little-falace:14
418 little-falace:15,16
420 little-falace:12,21
421 little-falace:10,11
423 little-falace:13,18
422 little-falace:19,20
424 little-falace:7,8,9
425 little-falace:17
426 little-falace:27
427 little-falace:28,29,30
428 little-falace:1
429 malamed-emergencies:2,3 little-falace:1
''')
put('dentcast','''
374 cohen:1,4 rosenstiel:29,31
373 cohen:5 rosenstiel:3
378 cohen:1,4
376 rosenstiel:1,3
379 cohen:5,23 ese-restoration
380 rosenstiel:3,4
381 proffit:7,20 rosenstiel:3
382 little-falace:1,24,29,30
383 rosenstiel:7,8
384 rosenstiel:14
387 rosenstiel:30 phillips13:6,7
388 rosenstiel:29,31
392 rosenstiel:15
394 rosenstiel:18 efp-stage4
393 ese-restoration sr-endocrowns
395 rosenstiel:12 ese-restoration
396 rosenstiel:12 ese-restoration
397 rosenstiel:12 ese-restoration
404 rosenstiel:12 ese-restoration
403 ese-restoration sturdevant:6
405 misch-prosthetics:25,27,28
406 misch-complications:16
412 misch-prosthetics:26
413 misch-prosthetics:25 efp-periimplant
415 misch-prosthetics:13,16
480 misch-prosthetics:17,31
479 misch-contemporary:10,13,41 efp-periimplant
481 misch-contemporary:23,24,25,33
482 rosenstiel:23
483 rosenstiel:23,25
484 rosenstiel:8 sr-veneers
485 rosenstiel:30 sr-veneers
486 carranza:65,66
487 rosenstiel:4
488 rosenstiel:4
489 rosenstiel:4 tooth-wear-consensus
490 rosenstiel:4 tooth-wear-consensus
491 tooth-wear-consensus
492 de-bruxism
493 cohen:22
494 sturdevant:2 deep-caries-s3
496 rosenstiel:14
495 rosenstiel:2,14,18
499 zarb13:4,5,9,12,13 misch-prosthetics:29
497 misch-prosthetics:22,29 zarb13:17
498 phillips13:10 rosenstiel:25
500 phillips13:6,10 rosenstiel:30
501 phillips13:10
502 sr-ids sr-dme sturdevant:6
503 sturdevant:5,6 ese-restoration
504 sturdevant:6,7,9
505 cochrane-handbook carranza:2,3
506 cohen:13 misch-prosthetics:1 cochrane-handbook
507 cochrane-handbook carranza:2,3
''')
