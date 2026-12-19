;;; =====================================================================
;;; System ekspertowy "So you want to watch YouTube" - BAZA WIEDZY (CLIPS)
;;;
;;; Cala wiedza dziedzinowa (pytania, przejscia miedzy nimi, rekomendacje)
;;; jest wylacznie w tym pliku. Warstwa GUI (Python) nie zawiera zadnych
;;; danych przedmiotowych - zna tylko symbole z tego pliku i teksty z JSON.
;;;
;;; Protokol z interfejsem:
;;;   GUI -> CLIPS : (answer (question <id>) (value <symbol>))
;;;                  po jednym fakcie na kazda wybrana odpowiedz
;;;                  (pytania wielokrotnego wyboru dostaja wiele faktow)
;;;   CLIPS -> GUI : (question ...)        prosba o zadanie pytania
;;;                  (recommendation ...)  rozwiazanie koncowe
;;;
;;; Fakty (question ...) to jedyne fakty "sterujace" i sa tylko prosba
;;; do interfejsu o wyswietlenie pytania. Kolejne pytanie powstaje wylacznie
;;; z odpowiedzi juz uzyskanych od uzytkownika (slot "after"/"via" to ta
;;; odpowiedz-kontekst). Rekomendacje nie sa faktami poczatkowymi - kazda
;;; jest budowana przez regule produkcji w trakcie dialogu.
;;; =====================================================================

;;; Odpowiedz uzytkownika (dane przedmiotowe, symbole zachowuja forme)
(deftemplate answer
   (slot question (type SYMBOL))
   (slot value (type SYMBOL)))

;;; Prosba do GUI o zadanie pytania
;;;   section - dzial schematu (start / vlogger / someone-else / musician)
;;;   choice  - single (jedna odpowiedz) albo multiple (wiele odpowiedzi)
;;;   after, via - pytanie i odpowiedz, z ktorych wynika to pytanie
(deftemplate question
   (slot id (type SYMBOL))
   (slot section (type SYMBOL))
   (slot choice (type SYMBOL) (allowed-symbols single multiple) (default single))
   (slot after (type SYMBOL) (default none))
   (slot via (type SYMBOL) (default none)))

;;; Rozwiazanie koncowe: polecany kanal
(deftemplate recommendation
   (slot channel (type SYMBOL))
   (slot section (type SYMBOL)))

;;; ---------------------------------------------------------------------
;;; Pytanie startowe
;;; ---------------------------------------------------------------------
(defrule ask-content-type
   (not (answer (question content-type)))
   =>
   (assert (question (id content-type) (section start) (choice multiple))))
;;; ---------------------------------------------------------------------
;;; START
;;; ---------------------------------------------------------------------
;; content-type: What do you want to watch? (pick all that apply)
(defrule ask-collab-or-single
   (answer (question content-type) (value vlogger))
   (not (answer (question collab-or-single)))
   =>
   (assert (question (id collab-or-single) (section vlogger) (choice single)
                     (after content-type) (via vlogger))))

(defrule ask-else-watch
   (answer (question content-type) (value someone-else))
   (not (answer (question else-watch)))
   =>
   (assert (question (id else-watch) (section someone-else) (choice multiple)
                     (after content-type) (via someone-else))))

(defrule ask-wizard-or-muggle
   (answer (question content-type) (value musician))
   (not (answer (question wizard-or-muggle)))
   =>
   (assert (question (id wizard-or-muggle) (section musician) (choice single)
                     (after content-type) (via musician))))

;;; ---------------------------------------------------------------------
;;; GALAZ: VLOGGER
;;; ---------------------------------------------------------------------
;; collab-or-single: Do you want a collab or single channel?
(defrule ask-video-age
   (answer (question collab-or-single) (value collab))
   (not (answer (question video-age)))
   =>
   (assert (question (id video-age) (section vlogger) (choice single)
                     (after collab-or-single) (via collab))))

(defrule ask-accent
   (answer (question collab-or-single) (value single))
   (not (answer (question accent)))
   =>
   (assert (question (id accent) (section vlogger) (choice single)
                     (after collab-or-single) (via single))))

;; video-age: Do you want to watch new videos or two year old videos?
(defrule ask-relationships-feel
   (answer (question video-age) (value new))
   (not (answer (question relationships-feel)))
   =>
   (assert (question (id relationships-feel) (section vlogger) (choice single)
                     (after video-age) (via new))))

(defrule recommend-fiveawesomeguys
   (answer (question video-age) (value old))
   =>
   (assert (recommendation (channel fiveawesomeguys) (section vlogger))))

;; relationships-feel: People in relationships make you...
(defrule ask-doctor-who
   (answer (question relationships-feel) (value sick))
   (not (answer (question doctor-who)))
   =>
   (assert (question (id doctor-who) (section vlogger) (choice single)
                     (after relationships-feel) (via sick))))

(defrule recommend-vloglovers
   (answer (question relationships-feel) (value happy))
   =>
   (assert (recommendation (channel vloglovers) (section vlogger))))

;; doctor-who: Are you obsessed with Doctor Who?
(defrule recommend-tardistacular
   (answer (question doctor-who) (value absolutely))
   =>
   (assert (recommendation (channel tardistacular) (section vlogger))))

(defrule ask-people-count
   (answer (question doctor-who) (value whats-that))
   (not (answer (question people-count)))
   =>
   (assert (question (id people-count) (section vlogger) (choice single)
                     (after doctor-who) (via whats-that))))

;; people-count: How many people do you want to watch?
(defrule recommend-fiveawesomegirls
   (answer (question people-count) (value five))
   =>
   (assert (recommendation (channel fiveawesomegirls) (section vlogger))))

(defrule ask-short-or-tall
   (answer (question people-count) (value two))
   (not (answer (question short-or-tall)))
   =>
   (assert (question (id short-or-tall) (section vlogger) (choice single)
                     (after people-count) (via two))))

;; short-or-tall: Do you want to watch short or tall people?
(defrule recommend-shortsisters756
   (answer (question short-or-tall) (value short))
   =>
   (assert (recommendation (channel shortsisters756) (section vlogger))))

(defrule ask-girls-or-boys-tall
   (answer (question short-or-tall) (value tall))
   (not (answer (question girls-or-boys-tall)))
   =>
   (assert (question (id girls-or-boys-tall) (section vlogger) (choice single)
                     (after short-or-tall) (via tall))))

;; girls-or-boys-tall: Girls or boys?
(defrule recommend-sistersalad
   (answer (question girls-or-boys-tall) (value girls))
   =>
   (assert (recommendation (channel sistersalad) (section vlogger))))

(defrule recommend-vlogbrothers
   (answer (question girls-or-boys-tall) (value boys))
   =>
   (assert (recommendation (channel vlogbrothers) (section vlogger))))

;; accent: What kind of accent do you like?
(defrule ask-david-tennant
   (answer (question accent) (value british))
   (not (answer (question david-tennant)))
   =>
   (assert (question (id david-tennant) (section vlogger) (choice single)
                     (after accent) (via british))))

(defrule ask-sings
   (answer (question accent) (value american))
   (not (answer (question sings)))
   =>
   (assert (question (id sings) (section vlogger) (choice single)
                     (after accent) (via american))))

(defrule ask-canada-cool
   (answer (question accent) (value something-else))
   (not (answer (question canada-cool)))
   =>
   (assert (question (id canada-cool) (section vlogger) (choice single)
                     (after accent) (via something-else))))

;; david-tennant: Do you find David Tennant attractive?
(defrule recommend-littleradge
   (answer (question david-tennant) (value duh))
   =>
   (assert (recommendation (channel littleradge) (section vlogger))))

(defrule ask-boys-instrument
   (answer (question david-tennant) (value no))
   (not (answer (question boys-instrument)))
   =>
   (assert (question (id boys-instrument) (section vlogger) (choice single)
                     (after david-tennant) (via no))))

;; boys-instrument: Well then, are boys who play an instrument hot?
(defrule ask-hate-twilight
   (answer (question boys-instrument) (value yes))
   (not (answer (question hate-twilight)))
   =>
   (assert (question (id hate-twilight) (section vlogger) (choice single)
                     (after boys-instrument) (via yes))))

(defrule ask-scripted-or-spontaneous
   (answer (question boys-instrument) (value no))
   (not (answer (question scripted-or-spontaneous)))
   =>
   (assert (question (id scripted-or-spontaneous) (section vlogger) (choice single)
                     (after boys-instrument) (via no))))

;; hate-twilight: Do you hate Twilight?
(defrule recommend-nerimon
   (answer (question hate-twilight) (value yes))
   =>
   (assert (recommendation (channel nerimon) (section vlogger))))

(defrule recommend-get-out-of-my-flowchart
   (answer (question hate-twilight) (value no))
   =>
   (assert (recommendation (channel get-out-of-my-flowchart) (section vlogger))))

(defrule recommend-charlieissocoollike
   (answer (question hate-twilight) (value dont-care))
   =>
   (assert (recommendation (channel charlieissocoollike) (section vlogger))))

;; scripted-or-spontaneous: Do you prefer scripted or spontaneous videos?
(defrule recommend-missxrojas
   (answer (question scripted-or-spontaneous) (value spontaneous))
   =>
   (assert (recommendation (channel missxrojas) (section vlogger))))

(defrule recommend-electricfaeriedust
   (answer (question scripted-or-spontaneous) (value scripted))
   =>
   (assert (recommendation (channel electricfaeriedust) (section vlogger))))

;; canada-cool: Canada's cool, right?
(defrule recommend-gunarolla
   (answer (question canada-cool) (value yeah))
   =>
   (assert (recommendation (channel gunarolla) (section vlogger))))

(defrule ask-funnier
   (answer (question canada-cool) (value canada-sucks))
   (not (answer (question funnier)))
   =>
   (assert (question (id funnier) (section vlogger) (choice single)
                     (after canada-cool) (via canada-sucks))))

;; funnier: Which is funnier?
(defrule recommend-robofillet
   (answer (question funnier) (value chicken-jokes))
   =>
   (assert (recommendation (channel robofillet) (section vlogger))))

(defrule recommend-communitychannel
   (answer (question funnier) (value self-deprecating))
   =>
   (assert (recommendation (channel communitychannel) (section vlogger))))

;; sings: Someone who sometimes sings or never sings?
(defrule ask-rapping
   (answer (question sings) (value sometimes))
   (not (answer (question rapping)))
   =>
   (assert (question (id rapping) (section vlogger) (choice single)
                     (after sings) (via sometimes))))

(defrule ask-daily-videos
   (answer (question sings) (value never))
   (not (answer (question daily-videos)))
   =>
   (assert (question (id daily-videos) (section vlogger) (choice single)
                     (after sings) (via never))))

;; rapping: Do you like rapping?
(defrule recommend-hayleyghoover
   (answer (question rapping) (value yes))
   =>
   (assert (recommendation (channel hayleyghoover) (section vlogger))))

(defrule ask-breakfast-songs
   (answer (question rapping) (value no))
   (not (answer (question breakfast-songs)))
   =>
   (assert (question (id breakfast-songs) (section vlogger) (choice single)
                     (after rapping) (via no))))

;; breakfast-songs: Do you only like songs about breakfast?
(defrule recommend-wheezywaiter
   (answer (question breakfast-songs) (value of-course))
   =>
   (assert (recommendation (channel wheezywaiter) (section vlogger))))

(defrule ask-charts-graphs
   (answer (question breakfast-songs) (value um-no))
   (not (answer (question charts-graphs)))
   =>
   (assert (question (id charts-graphs) (section vlogger) (choice single)
                     (after breakfast-songs) (via um-no))))

;; charts-graphs: Do you really like charts and graphs?
(defrule recommend-mickeleh
   (answer (question charts-graphs) (value yes))
   =>
   (assert (recommendation (channel mickeleh) (section vlogger))))

(defrule ask-all-caps
   (answer (question charts-graphs) (value not-really))
   (not (answer (question all-caps)))
   =>
   (assert (question (id all-caps) (section vlogger) (choice single)
                     (after charts-graphs) (via not-really))))

;; all-caps: Do you love ALL CAPS?
(defrule ask-girls-or-boys-rule
   (answer (question all-caps) (value yes))
   (not (answer (question girls-or-boys-rule)))
   =>
   (assert (question (id girls-or-boys-rule) (section vlogger) (choice single)
                     (after all-caps) (via yes))))

(defrule ask-insist-fiveawesomegirl
   (answer (question all-caps) (value not-my-style))
   (not (answer (question insist-fiveawesomegirl)))
   =>
   (assert (question (id insist-fiveawesomegirl) (section vlogger) (choice single)
                     (after all-caps) (via not-my-style))))

;; girls-or-boys-rule: Do girls or boys rule?
(defrule recommend-italktosnakes
   (answer (question girls-or-boys-rule) (value girls))
   =>
   (assert (recommendation (channel italktosnakes) (section vlogger))))

(defrule recommend-lukeconard
   (answer (question girls-or-boys-rule) (value boys))
   =>
   (assert (recommendation (channel lukeconard) (section vlogger))))

;; insist-fiveawesomegirl: Do you insist on watching a FiveAwesomeGirl?
(defrule recommend-devilishlypure
   (answer (question insist-fiveawesomegirl) (value yes))
   =>
   (assert (recommendation (channel devilishlypure) (section vlogger))))

(defrule ask-happy-people
   (answer (question insist-fiveawesomegirl) (value no))
   (not (answer (question happy-people)))
   =>
   (assert (question (id happy-people) (section vlogger) (choice single)
                     (after insist-fiveawesomegirl) (via no))))

;; happy-people: Do you like really, really happy people?
(defrule recommend-hopeonatenspeed
   (answer (question happy-people) (value happy))
   =>
   (assert (recommendation (channel hopeonatenspeed) (section vlogger))))

(defrule ask-talk-speed
   (answer (question happy-people) (value sad))
   (not (answer (question talk-speed)))
   =>
   (assert (question (id talk-speed) (section vlogger) (choice single)
                     (after happy-people) (via sad))))

;; talk-speed: When not singing, you want your vlogger to...
(defrule recommend-fizzylimon
   (answer (question talk-speed) (value fast))
   =>
   (assert (recommendation (channel fizzylimon) (section vlogger))))

(defrule ask-review-topic
   (answer (question talk-speed) (value slow))
   (not (answer (question review-topic)))
   =>
   (assert (question (id review-topic) (section vlogger) (choice multiple)
                     (after talk-speed) (via slow))))

;; review-topic: You prefer your vlogger to review... (pick all that apply)
(defrule recommend-ijustine
   (answer (question review-topic) (value technology))
   =>
   (assert (recommendation (channel ijustine) (section vlogger))))

(defrule recommend-bandgeek8408
   (answer (question review-topic) (value books))
   =>
   (assert (recommendation (channel bandgeek8408) (section vlogger))))

;; daily-videos: Do you want daily videos?
(defrule recommend-breakingnyc
   (answer (question daily-videos) (value yes))
   =>
   (assert (recommendation (channel breakingnyc) (section vlogger))))

(defrule ask-need-advice
   (answer (question daily-videos) (value no))
   (not (answer (question need-advice)))
   =>
   (assert (question (id need-advice) (section vlogger) (choice single)
                     (after daily-videos) (via no))))

;; need-advice: Do you need advice?
(defrule recommend-peron75
   (answer (question need-advice) (value yes))
   =>
   (assert (recommendation (channel peron75) (section vlogger))))

(defrule ask-different-versions
   (answer (question need-advice) (value no))
   (not (answer (question different-versions)))
   =>
   (assert (question (id different-versions) (section vlogger) (choice single)
                     (after need-advice) (via no))))

;; different-versions: Do you like seeing people play different versions of themselves?
(defrule recommend-elmify
   (answer (question different-versions) (value yes))
   =>
   (assert (recommendation (channel elmify) (section vlogger))))

(defrule ask-subscribers
   (answer (question different-versions) (value no))
   (not (answer (question subscribers)))
   =>
   (assert (question (id subscribers) (section vlogger) (choice single)
                     (after different-versions) (via no))))

;; subscribers: How many subscribers do you prefer they have?
(defrule ask-watch-someone
   (answer (question subscribers) (value more))
   (not (answer (question watch-someone)))
   =>
   (assert (question (id watch-someone) (section vlogger) (choice multiple)
                     (after subscribers) (via more))))

(defrule ask-typography
   (answer (question subscribers) (value less))
   (not (answer (question typography)))
   =>
   (assert (question (id typography) (section vlogger) (choice single)
                     (after subscribers) (via less))))

;; watch-someone: Do you want to watch someone who... (pick all that apply)
(defrule recommend-pogobat
   (answer (question watch-someone) (value world-issues))
   =>
   (assert (recommendation (channel pogobat) (section vlogger))))

(defrule recommend-michellephan
   (answer (question watch-someone) (value make-up))
   =>
   (assert (recommendation (channel michellephan) (section vlogger))))

(defrule recommend-meekakitty
   (answer (question watch-someone) (value rant-adorable))
   =>
   (assert (recommendation (channel meekakitty) (section vlogger))))

;; typography: Typography is cool.
(defrule recommend-xperpetualmotion
   (answer (question typography) (value agreed))
   =>
   (assert (recommendation (channel xperpetualmotion) (section vlogger))))

(defrule ask-only-fiveawesomes
   (answer (question typography) (value whats-typography))
   (not (answer (question only-fiveawesomes)))
   =>
   (assert (question (id only-fiveawesomes) (section vlogger) (choice single)
                     (after typography) (via whats-typography))))

;; only-fiveawesomes: Do you only watch FiveAwesomes?
(defrule ask-girls-or-boys-fiveawesomes
   (answer (question only-fiveawesomes) (value yes))
   (not (answer (question girls-or-boys-fiveawesomes)))
   =>
   (assert (question (id girls-or-boys-fiveawesomes) (section vlogger) (choice single)
                     (after only-fiveawesomes) (via yes))))

(defrule recommend-thatzak
   (answer (question only-fiveawesomes) (value who-are-they))
   =>
   (assert (recommendation (channel thatzak) (section vlogger))))

;; girls-or-boys-fiveawesomes: Girls or boys?
(defrule recommend-owlssayhooot
   (answer (question girls-or-boys-fiveawesomes) (value girls))
   =>
   (assert (recommendation (channel owlssayhooot) (section vlogger))))

(defrule recommend-alanvlogs
   (answer (question girls-or-boys-fiveawesomes) (value boys))
   =>
   (assert (recommendation (channel alanvlogs) (section vlogger))))

;;; ---------------------------------------------------------------------
;;; GALAZ: SOMEONE ELSE
;;; ---------------------------------------------------------------------
;; else-watch: Which do you want to watch? (pick all that apply)
(defrule ask-fantasy
   (answer (question else-watch) (value web-series))
   (not (answer (question fantasy)))
   =>
   (assert (question (id fantasy) (section someone-else) (choice single)
                     (after else-watch) (via web-series))))

(defrule ask-more-interesting
   (answer (question else-watch) (value weekly-show))
   (not (answer (question more-interesting)))
   =>
   (assert (question (id more-interesting) (section someone-else) (choice single)
                     (after else-watch) (via weekly-show))))

(defrule ask-dominos
   (answer (question else-watch) (value something-else))
   (not (answer (question dominos)))
   =>
   (assert (question (id dominos) (section someone-else) (choice single)
                     (after else-watch) (via something-else))))

;; fantasy: Which fantasy is cooler?
(defrule recommend-scarheadshow
   (answer (question fantasy) (value harry-potter))
   =>
   (assert (recommendation (channel scarheadshow) (section someone-else))))

(defrule recommend-watchtheguild
   (answer (question fantasy) (value world-of-warcraft))
   =>
   (assert (recommendation (channel watchtheguild) (section someone-else))))

;; more-interesting: Which do you find more interesting?
(defrule recommend-whatthebuckshow
   (answer (question more-interesting) (value celebrity-gossip))
   =>
   (assert (recommendation (channel whatthebuckshow) (section someone-else))))

(defrule recommend-raywilliamjohnson
   (answer (question more-interesting) (value viral-videos))
   =>
   (assert (recommendation (channel raywilliamjohnson) (section someone-else))))

;; dominos: Dominos are awesome.
(defrule recommend-flippycat
   (answer (question dominos) (value agree))
   =>
   (assert (recommendation (channel flippycat) (section someone-else))))

(defrule ask-destroy
   (answer (question dominos) (value disagree))
   (not (answer (question destroy)))
   =>
   (assert (question (id destroy) (section someone-else) (choice single)
                     (after dominos) (via disagree))))

;; destroy: Do you like seeing things get destroyed?
(defrule ask-blender-or-microwave
   (answer (question destroy) (value absolutely))
   (not (answer (question blender-or-microwave)))
   =>
   (assert (question (id blender-or-microwave) (section someone-else) (choice single)
                     (after destroy) (via absolutely))))

(defrule ask-special-effects
   (answer (question destroy) (value not-really))
   (not (answer (question special-effects)))
   =>
   (assert (question (id special-effects) (section someone-else) (choice single)
                     (after destroy) (via not-really))))

;; blender-or-microwave: In the blender or microwave?
(defrule recommend-blendtec
   (answer (question blender-or-microwave) (value blender))
   =>
   (assert (recommendation (channel blendtec) (section someone-else))))

(defrule recommend-jpizzle1122
   (answer (question blender-or-microwave) (value microwave))
   =>
   (assert (recommendation (channel jpizzle1122) (section someone-else))))

;; special-effects: How about special effects?
(defrule ask-would-rather-be
   (answer (question special-effects) (value bring-it-on))
   (not (answer (question would-rather-be)))
   =>
   (assert (question (id would-rather-be) (section someone-else) (choice multiple)
                     (after special-effects) (via bring-it-on))))

(defrule ask-skit
   (answer (question special-effects) (value no-thanks))
   (not (answer (question skit)))
   =>
   (assert (question (id skit) (section someone-else) (choice single)
                     (after special-effects) (via no-thanks))))

;; would-rather-be: Would you rather they be... (pick all that apply)
(defrule recommend-freddiew
   (answer (question would-rather-be) (value explosive))
   =>
   (assert (recommendation (channel freddiew) (section someone-else))))

(defrule recommend-kickthepj
   (answer (question would-rather-be) (value art-based))
   =>
   (assert (recommendation (channel kickthepj) (section someone-else))))

(defrule recommend-mysteryguitarman
   (answer (question would-rather-be) (value music-based))
   =>
   (assert (recommendation (channel mysteryguitarman) (section someone-else))))

;; skit: Do you want to watch a skit?
(defrule ask-offended-skit
   (answer (question skit) (value sure))
   (not (answer (question offended-skit)))
   =>
   (assert (question (id offended-skit) (section someone-else) (choice single)
                     (after skit) (via sure))))

(defrule ask-play-game
   (answer (question skit) (value no))
   (not (answer (question play-game)))
   =>
   (assert (question (id play-game) (section someone-else) (choice single)
                     (after skit) (via no))))

;; offended-skit: Are you easily offended?
(defrule ask-asian-or-white
   (answer (question offended-skit) (value yes))
   (not (answer (question asian-or-white)))
   =>
   (assert (question (id asian-or-white) (section someone-else) (choice single)
                     (after offended-skit) (via yes))))

(defrule recommend-shanedawsontv
   (answer (question offended-skit) (value no))
   =>
   (assert (recommendation (channel shanedawsontv) (section someone-else))))

;; asian-or-white: Would you rather watch Asian boys or white boys?
(defrule recommend-nigahiga
   (answer (question asian-or-white) (value asian))
   =>
   (assert (recommendation (channel nigahiga) (section someone-else))))

(defrule recommend-smosh
   (answer (question asian-or-white) (value white))
   =>
   (assert (recommendation (channel smosh) (section someone-else))))

;; play-game: Want to play a game?
(defrule recommend-truthorfail
   (answer (question play-game) (value yes))
   =>
   (assert (recommendation (channel truthorfail) (section someone-else))))

(defrule ask-statistics
   (answer (question play-game) (value no))
   (not (answer (question statistics)))
   =>
   (assert (question (id statistics) (section someone-else) (choice single)
                     (after play-game) (via no))))

;; statistics: Do you like statistics?
(defrule recommend-thewillofdc
   (answer (question statistics) (value yes))
   =>
   (assert (recommendation (channel thewillofdc) (section someone-else))))

(defrule ask-public-pranks
   (answer (question statistics) (value no))
   (not (answer (question public-pranks)))
   =>
   (assert (question (id public-pranks) (section someone-else) (choice single)
                     (after statistics) (via no))))

;; public-pranks: How about public pranks?
(defrule recommend-improveeverywhere
   (answer (question public-pranks) (value yes))
   =>
   (assert (recommendation (channel improveeverywhere) (section someone-else))))

(defrule ask-help-charity
   (answer (question public-pranks) (value no))
   (not (answer (question help-charity)))
   =>
   (assert (question (id help-charity) (section someone-else) (choice single)
                     (after public-pranks) (via no))))

;; help-charity: Want to help charity?
(defrule recommend-unculturedproject
   (answer (question help-charity) (value yes))
   =>
   (assert (recommendation (channel unculturedproject) (section someone-else))))

(defrule recommend-fred
   (answer (question help-charity) (value no))
   =>
   (assert (recommendation (channel fred) (section someone-else))))

;;; ---------------------------------------------------------------------
;;; GALAZ: MUSICIAN
;;; ---------------------------------------------------------------------
;; wizard-or-muggle: Wizard rocker or Muggle musician?
(defrule ask-wizard-rock-is
   (answer (question wizard-or-muggle) (value wizard))
   (not (answer (question wizard-rock-is)))
   =>
   (assert (question (id wizard-rock-is) (section musician) (choice single)
                     (after wizard-or-muggle) (via wizard))))

(defrule ask-must-exist
   (answer (question wizard-or-muggle) (value muggle))
   (not (answer (question must-exist)))
   =>
   (assert (question (id must-exist) (section musician) (choice single)
                     (after wizard-or-muggle) (via muggle))))

;; wizard-rock-is: Wizard rock is...
(defrule recommend-feltbeats
   (answer (question wizard-rock-is) (value kind-of-weird))
   =>
   (assert (recommendation (channel feltbeats) (section musician))))

(defrule ask-live-only
   (answer (question wizard-rock-is) (value awesome))
   (not (answer (question live-only)))
   =>
   (assert (question (id live-only) (section musician) (choice single)
                     (after wizard-rock-is) (via awesome))))

;; live-only: Do you only want live performances?
(defrule recommend-karenswrockvideos
   (answer (question live-only) (value yes))
   =>
   (assert (recommendation (channel karenswrockvideos) (section musician))))

(defrule ask-too-cheap
   (answer (question live-only) (value no))
   (not (answer (question too-cheap)))
   =>
   (assert (question (id too-cheap) (section musician) (choice single)
                     (after live-only) (via no))))

;; too-cheap: Are you too cheap to buy Ministry of Magic CDs?
(defrule recommend-ministryofmagicmusic
   (answer (question too-cheap) (value weasley))
   =>
   (assert (recommendation (channel ministryofmagicmusic) (section musician))))

(defrule ask-whomping-willow
   (answer (question too-cheap) (value malfoy))
   (not (answer (question whomping-willow)))
   =>
   (assert (question (id whomping-willow) (section musician) (choice single)
                     (after too-cheap) (via malfoy))))

;; whomping-willow: The Whomping Willow is awesome.
(defrule recommend-butterbeerwrocks
   (answer (question whomping-willow) (value disagree))
   =>
   (assert (recommendation (channel butterbeerwrocks) (section musician))))

(defrule recommend-thewhompingwillows
   (answer (question whomping-willow) (value agree))
   =>
   (assert (recommendation (channel thewhompingwillows) (section musician))))

;; must-exist: Is it necessary that they actually exist?
(defrule recommend-paigerailstone
   (answer (question must-exist) (value no))
   =>
   (assert (recommendation (channel paigerailstone) (section musician))))

(defrule ask-lost-best
   (answer (question must-exist) (value yes))
   (not (answer (question lost-best)))
   =>
   (assert (question (id lost-best) (section musician) (choice single)
                     (after must-exist) (via yes))))

;; lost-best: Is Lost the best show ever?
(defrule recommend-theoceanicsixmusic
   (answer (question lost-best) (value absolutely))
   =>
   (assert (recommendation (channel theoceanicsixmusic) (section musician))))

(defrule ask-couples-music
   (answer (question lost-best) (value not-at-all))
   (not (answer (question couples-music)))
   =>
   (assert (question (id couples-music) (section musician) (choice single)
                     (after lost-best) (via not-at-all))))

;; couples-music: Do you like it when couples make music?
(defrule ask-electronica
   (answer (question couples-music) (value yes))
   (not (answer (question electronica)))
   =>
   (assert (question (id electronica) (section musician) (choice single)
                     (after couples-music) (via yes))))

(defrule ask-offended-music
   (answer (question couples-music) (value blech))
   (not (answer (question offended-music)))
   =>
   (assert (question (id offended-music) (section musician) (choice single)
                     (after couples-music) (via blech))))

;; electronica: Do you like electronica?
(defrule recommend-allcapsmusic
   (answer (question electronica) (value yes))
   =>
   (assert (recommendation (channel allcapsmusic) (section musician))))

(defrule recommend-pomplamoosemusic
   (answer (question electronica) (value no))
   =>
   (assert (recommendation (channel pomplamoosemusic) (section musician))))

;; offended-music: Are you easily offended?
(defrule ask-ukuleles
   (answer (question offended-music) (value yes))
   (not (answer (question ukuleles)))
   =>
   (assert (question (id ukuleles) (section musician) (choice single)
                     (after offended-music) (via yes))))

(defrule recommend-boburnham
   (answer (question offended-music) (value no))
   =>
   (assert (recommendation (channel boburnham) (section musician))))

;; ukuleles: Do you really like ukuleles?
(defrule ask-nerdy-or-normal
   (answer (question ukuleles) (value heck-yes))
   (not (answer (question nerdy-or-normal)))
   =>
   (assert (question (id nerdy-or-normal) (section musician) (choice single)
                     (after ukuleles) (via heck-yes))))

(defrule ask-mellow-or-rock
   (answer (question ukuleles) (value not-really))
   (not (answer (question mellow-or-rock)))
   =>
   (assert (question (id mellow-or-rock) (section musician) (choice single)
                     (after ukuleles) (via not-really))))

;; nerdy-or-normal: Do you prefer really nerdy or normal songs?
(defrule recommend-sweetafton23
   (answer (question nerdy-or-normal) (value nerdy))
   =>
   (assert (recommendation (channel sweetafton23) (section musician))))

(defrule recommend-jaaaaaaa
   (answer (question nerdy-or-normal) (value normal))
   =>
   (assert (recommendation (channel jaaaaaaa) (section musician))))

;; mellow-or-rock: Do you want to mellow out or rock out?
(defrule recommend-songsfrompaul
   (answer (question mellow-or-rock) (value mellow))
   =>
   (assert (recommendation (channel songsfrompaul) (section musician))))

(defrule ask-normal-or-strange
   (answer (question mellow-or-rock) (value rock))
   (not (answer (question normal-or-strange)))
   =>
   (assert (question (id normal-or-strange) (section musician) (choice single)
                     (after mellow-or-rock) (via rock))))

;; normal-or-strange: Relatively normal or strange lyrics?
(defrule ask-piano-or-guitar
   (answer (question normal-or-strange) (value normal))
   (not (answer (question piano-or-guitar)))
   =>
   (assert (question (id piano-or-guitar) (section musician) (choice single)
                     (after normal-or-strange) (via normal))))

(defrule ask-miley-or-randomness
   (answer (question normal-or-strange) (value strange))
   (not (answer (question miley-or-randomness)))
   =>
   (assert (question (id miley-or-randomness) (section musician) (choice single)
                     (after normal-or-strange) (via strange))))

;; piano-or-guitar: Piano rock or guitar rock?
(defrule recommend-mikelombardomusic
   (answer (question piano-or-guitar) (value piano))
   =>
   (assert (recommendation (channel mikelombardomusic) (section musician))))

(defrule recommend-doctornoise
   (answer (question piano-or-guitar) (value guitar))
   =>
   (assert (recommendation (channel doctornoise) (section musician))))

;; miley-or-randomness: Which is better - Miley Cyrus or randomness?
(defrule recommend-davedays
   (answer (question miley-or-randomness) (value miley))
   =>
   (assert (recommendation (channel davedays) (section musician))))

(defrule recommend-rhettandlink
   (answer (question miley-or-randomness) (value randomness))
   =>
   (assert (recommendation (channel rhettandlink) (section musician))))

