# Deliverable 04 - Mini Systematic Review + PRISMA 2020 + Gap Analysis

Course: Research Methods and Scientific Integrity in AI and Advanced Technologies\
Universidad Nacional Mayor de San Marcos - UNMSM, 2026-II\
Student: Deisy Lizbeth Acosta Ticse

**Design:** rapid review (one human reviewer, AI-assisted first-pass screening), reported with PRISMA 2020. Full texts were assessed in two rounds: 24 October 2026, with a cap of 10 studies under a pre-specified prioritisation rule, and 19–20 December 2026, when the cap was lifted and every report sought was assessed or declared not retrieved (Deviation 3 in [`PROTOCOL.md`](PROTOCOL.md)).

**Review question:** What comparative evidence exists on tools based on generative large language models that are designed to elicit higher-education students' own reasoning, and what effects do they report on reflection/metacognition, self-regulation, critical thinking, AI dependence, academic integrity and learning performance?

## Components required by the brief

| Component | File |
|---|---|
| 1. Key articles from a documented Boolean search in Semantic Scholar (brief: 10; minimum later set by the instructor: 22; included: 27) | Search string and log: [`search/search_notes.md`](search/search_notes.md), [`search/run_search.py`](search/run_search.py), [`search/search_log.tsv`](search/search_log.tsv) · Included studies: [`synthesis/D04_extraction_and_gaps.xlsx`](synthesis/D04_extraction_and_gaps.xlsx) (sheet *Extraction_matrix*) · Zotero/Mendeley import: [`synthesis/D04_included_27.ris`](synthesis/D04_included_27.ris) |
| 2. PRISMA 2020 flow diagram (official template), four phases, counts that add up | Current (round 2, 20 Dec 2026): [`prisma/PRISMA_2020_flow_D04.pdf`](prisma/PRISMA_2020_flow_D04.pdf) (counts in [`prisma/counts.json`](prisma/counts.json)) · Round 1 version on the official Word template (24 Oct 2026, superseded): [`prisma/PRISMA_2020_flow_D04_Acosta.pdf`](prisma/PRISMA_2020_flow_D04_Acosta.pdf) |
| 3. Gap analysis table (knowledge · methodological · contextual · theoretical) with evidence from the corpus | [`synthesis/D04_extraction_and_gaps.xlsx`](synthesis/D04_extraction_and_gaps.xlsx) (sheet *Gap_analysis*) |

## Method record
- Protocol, criteria, pilots, deviations and decisions with dates: [`PROTOCOL.md`](PROTOCOL.md)
- Screening files (pilots, AI first pass, blind verification, full-text assessment round 1 and round 2): [`screening/`](screening/)

**Counts:** identified 617 → duplicates 2 → screened 615 → excluded at title/abstract 507 (human 98, tool 409) → sought 108 → not retrieved 30 → assessed 78 → excluded 51 (E3 36, E2 4, E6 4, E5 3, E7 2, E9 1, E4 1) → **included 27**. Round 1 (October) counts: not retrieved 11, not assessed after the cap 75, assessed 22, excluded 12, included 10.

## Declared limitations
Single human reviewer; single database (Semantic Scholar); AI-assisted first pass at title/abstract (blind verification: 1 of 45 sampled exclusions rescued, 2.2 %); 30 full texts not retrieved, concentrated in subscription publishers (IEEE, Wiley, Springer, Emerald), which may bias the sample towards open-access studies; no citation searching ("other methods" branch); several included studies do not name the LLM; two included studies are at high risk of bias (S14) or of doubtful integrity (S16), and are flagged in the extraction matrix rather than excluded, because the criteria do not exclude on quality. Full-text PDFs are kept locally by the author and are not redistributed here; they are available to the instructor on request.

## AI-use disclosure
Claude (Anthropic) was used to run and document the search, to perform the first-pass title/abstract screening under criteria set and piloted by the author, to extract full-text evidence, and to draft the extraction matrix. The author wrote the gap statements; Claude checked them against the extraction matrix, corrected counts and edited the English, and the author approved the final text. All eligibility decisions are the author's.

**Update of 19–20 December 2026.** In this extension I used Claude Opus 5.5 (Anthropic) and Gemini (Google), the latter in two ways: Deep Research and the assistant built into Google Sheets. I classify each use according to my personal AI-use policy.

(a) Claude built the full-text queue with the eleven reports not retrieved in October and the records from priority 35 onwards, in the order set in October, together with a criteria sheet and an instructions sheet. It searched, without success, for a way to access the UNMSM library. When I decided to assess the whole queue, it transferred to the "Cola" sheet the changes I had made in the Gemini sheets and added a record that was missing (green).

(b) Claude re-ran the search string in Semantic Scholar, which returned 188 new records, and prepared a sheet to screen them; I used none of them (green).

(c) Gemini Deep Research made a first attempt to locate the full texts and split the queue into two sheets, open access and subscription, which I used as a workspace. Its results were incomplete: it marked open-access articles as not retrieved, and I did not use them to make decisions. I replaced its notes with my own and retrieved each text myself, from open versions and Google Scholar. I also tried the institutional access of UPCH and UPC; the UNMSM library was not available. The texts I could not obtain are recorded as not retrieved (green).

(d) Claude reviewed D04 and pointed out its weaknesses, and then reviewed three versions of my assessment sheet. It pointed out inconsistencies with my criteria: open-access articles marked as not retrieved, exclusions without a PDF page, miscoded preprints and doubts about specific cases. It also pointed out errors in the composition of the queue. I decided each case, including removing the cap to assess the whole queue (amber).

(e) Claude calculated the PRISMA counts, redrew the diagram and generated counts.json and the .ris file of the 27 studies (green).

(f) Claude prefilled the extraction matrix (S11 to S27) with my assessment notes translated into English; I completed the matrix from the PDFs (green).

(g) The Gemini assistant in Google Sheets, without access to the PDFs, corrected the spelling of my texts in the matrix and the gap table and translated them into English (green). (h) It also pointed out possible calculation inconsistencies in the values I extracted; I recalculated them and decided each case (amber).

(i) Claude spot-checked figures in the matrix and the totals of the gap table. It pointed out errors, which I corrected, and two points for review, which I resolved. It also verified the DOI of one study (amber).

(j) I wrote Deviation 3 and incorporated three sentences proposed by Claude (amber); Claude translated it into English (green).

(k) Claude drafted the README update: design, counts and limitations (amber).

(l) Claude prepared guidelines for Deviation 3 and for this declaration, with the record of what happened in the session and a template, from which I took some parts; I wrote this declaration (amber). Claude reviewed its spelling and facts and translated it into English (green).

The eligibility decisions, the extraction and critical appraisal of the studies, the check of S16 in PubPeer and in the Retraction Watch Database (http://retractiondatabase.org/, accessed 20 December 2026) and the gap table are mine. I did not request prior approval for the amber uses; they remain pending Dr. Gaur's approval and are recorded in the interaction log.

The English version of this update was translated with the same tool from my Spanish original. [This sentence was added by the tool at the author's request.]

<details><summary>Original en castellano</summary>

**Actualización del 19 y 20 de diciembre de 2026.** En esta ampliación usé Claude Opus 5.5 (Anthropic) y Gemini (Google), este último de dos formas: Deep Research y el asistente integrado en Google Sheets. Clasifico cada uso según mi política personal de uso de IA.

(a) Claude armó la cola de texto completo con los once no recuperados de octubre y los registros desde la prioridad 35, en el orden fijado en octubre, junto con una hoja de criterios y otra de instrucciones. Buscó, sin resultado, cómo acceder a la biblioteca de la UNMSM. Cuando decidí evaluar la cola completa, pasó a la hoja "Cola" los cambios que hice en las hojas de Gemini y agregó un registro que faltaba (verde).

(b) Claude volvió a ejecutar la cadena de búsqueda en Semantic Scholar, que devolvió 188 registros nuevos, y preparó una planilla para tamizarlos; no usé ninguno (verde).

(c) Gemini Deep Research hizo un primer intento de localizar los textos completos y separó la cola en dos hojas, de acceso abierto y de pago, que usé como espacio de trabajo. Sus resultados fueron incompletos: marcó como no recuperados artículos de acceso abierto, y no los usé para decidir. Reemplacé sus notas por las mías y recuperé yo misma cada texto, en versiones abiertas y en Google Scholar. También intenté con los accesos de UPCH y UPC; la biblioteca de la UNMSM no estuvo disponible. Los textos que no conseguí constan como no recuperados (verde).

(d) Claude revisó el D04 y señaló sus debilidades, y después revisó tres versiones de mi planilla de evaluación. Señaló inconsistencias con mis criterios: artículos abiertos marcados como no recuperados, exclusiones sin página del PDF, preprints mal codificados y dudas sobre casos concretos. También señaló errores en la composición de la cola. Decidí cada caso, incluida la eliminación del tope para evaluar la cola completa (ámbar).

(e) Claude calculó los conteos del PRISMA, rehízo el diagrama y generó counts.json y el archivo .ris de los 27 estudios (verde).

(f) Claude prellenó la matriz de extracción (S11 a S27) con mis notas de evaluación traducidas al inglés; completé la matriz con los PDF (verde).

(g) El asistente de Gemini en Google Sheets, sin acceso a los PDF, corrigió la ortografía de mis textos de la matriz y de la tabla de vacíos y los tradujo al inglés (verde). (h) Además, señaló posibles inconsistencias de cálculo en los valores que extraje; los recalculé y decidí cada caso (ámbar).

(i) Claude comprobó al azar cifras de la matriz y los totales de la tabla de vacíos. Señaló errores, que corregí, y dos puntos de revisión, que resolví. También verificó el DOI de un estudio (ámbar).

(j) Redacté la Desviación 3 e incorporé tres frases propuestas por Claude (ámbar); Claude la tradujo al inglés (verde).

(k) Claude redactó la actualización del README: diseño, conteos y limitaciones (ámbar).

(l) Claude preparó pautas para la Desviación 3 y para esta declaración, con el registro de lo ocurrido en la sesión y una plantilla, de la que tomé algunas partes; redacté esta declaración (ámbar). Claude revisó su ortografía y sus hechos y la tradujo al inglés (verde).

Las decisiones de elegibilidad, la extracción y la valoración crítica de los estudios, la verificación de S16 en PubPeer y en la Retraction Watch Database (http://retractiondatabase.org/, consultada el 20 de diciembre de 2026) y la tabla de vacíos son mías. No solicité aprobación previa para los usos ámbar; quedan pendientes de la aprobación de la Dra. Gaur y constan en el registro de interacciones.

</details>
