# Rules (v0.16)

Every statement in a core's own code comments, readme and shipped files is classified by the rules
below. The rules describe what a statement *says*; they never judge whether it is true (see "Taken
at face value" in the README).

Comments are read as sentences, the way a person reads them: consecutive comment lines are joined,
a blank or decorative comment line (`====`, `----`) ends a paragraph, and table rows (columns lined
up with spaces, or `|` separators) are read one row at a time. A comment after code on the same line
stays on its own. Each rule counts at most once per sentence.

## Hardware side

| Rule | Points | Fires on | Reasoning |
|---|---|---|---|
| Reports a measurement taken on the original PCB | +3 | a measurement word (measured, logic analyzer, oscilloscope) together with the original PCB/board and a stated value | The most direct evidence a comment can carry. Measurements of the MiSTer itself (SignalTap, M10K, build numbers, SDRAM, PLL, clock-domain crossings) are excluded, and so are negated ones ("never been measured", "unmeasured"). |
| Notes where it differs from MAME, naming the source | +3 | "unlike MAME", "differs from MAME", "MAME doesn't model / emulate / implement ...", "schematic and MAME disagree", "bug in MAME", when the same sentence names where the core's version came from (schematic, PCB or board, silicon, recording, datasheet or documentation, fuse map, measurement, the game's own behaviour) or says MAME is wrong | A difference with its source named means the developer had another reference and checked. Not when the sentence says that source is missing or guessed at ("its PALs are undumped", "presumably"), and not when it agrees with MAME ("as MAME ignores it", "MAME does not model it either"). Loose words near "MAME" (differ, bug, never) are not enough: "0 of 92160 pixels differ" is a MAME *match*. |
| Notes a difference from MAME without saying where its own version came from | 0 | the forms above with no source named: "MAME ignores it", "diverged from MAME 21,817 instructions in", "one accumulator a sprite instead of MAME's per-tile restart" | A gap in MAME, a difference in output or the developer's own choice is not MAME, but it is not the hardware either: "the PPC403GA has a 2 KB instruction cache; MAME does not model it, so neither its size nor its timing is the chip's". Shown, not counted. |
| Says it was checked against the original PCB | +2 | verified / tested / checked / confirmed against or on the PCB, original board, arcade hardware | Only an explicit original board counts. Negated statements ("not yet confirmed", "haven't checked it on the PCB", "unverified", "until that is confirmed") do not fire. Nor does "verified on pcb" in quotation marks: that is MAME's annotation being quoted ("MAME annotates the 68000 as XTAL(12'000'000) "verified on pcb""), not the developer's own check. |
| Ships hardware documentation files | +2 | schematic sheets, schematic PDFs, PAL/GAL equations in the core's own folder | Having the documents is stronger than citing them. Files in bundled libraries, bench/lab folders and MiSTer accessory boards (`hardware/`) are excluded. |
| Says it was checked on "real hardware" | +1 | verified / tested on real hardware, on HW | On MiSTer, "real hardware" often means the MiSTer board itself, so this counts less than an explicit PCB. Excluded when the context is the FPGA (SignalTap, DE10, CRT, M10K, simulation, SDRAM, PLL, clock-domain crossings) and when negated ("UNVALIDATED ON HARDWARE"). |
| Cites hardware documentation that MAME's driver does not | +0.5 | schematic sheet/page, part numbers (74LS…, 82S…), Atari SP-/136xxx numbers, chip locations next to a chip word (PROM 7U, LS197 @5B), "based on the schematics" | Consulting documentation is not verification, so the weight is low. |
| Cites hardware references or measurements that MAME's driver also gives | 0 | as above, when *every* reference cited also appears in the MAME driver files for the same games (locations matched in any case, e.g. `dk3c.5l`); and a reported measurement whose precise figures (three or more decimals, e.g. 55.4859 Hz) all appear there too. Crystal frequencies in MHz are not treated as such figures: they are part values every source prints. | Copying them from MAME would look the same, so they prove nothing. Shown, not counted; each links to the MAME line. |

## MAME side

| Rule | Points | Fires on | Reasoning |
|---|---|---|---|
| Says it was translated or ported from MAME | −3 | translated / ported / transcribed / taken / carried over from MAME, "From MAME src/…", "MAME 1:1", "based on MAME", "a port of MAME's …", "based on the … from MAME" | The developer's own account of the source. Not when negated: "read off SP-316 sheet 3 rather than taken from MAME" is the opposite, and so is "this replaced a port of MAME's core". |
| Says it matches, follows or was checked against MAME | −2 | matches / verified / tested / bit-exact / pixel-exact against MAME; "we follow MAME", "ground truth: MAME", "MAME's numbers are what we model" | MAME as the reference. "Matching MAME convention" (a naming or polarity convention) does not count. |
| Keeps a MAME approximation | −1 | MAME's guess, hack, placeholder, surrogate, approximation kept | Where MAME itself notes a stand-in for unknown hardware. |
| Shares text with the MAME driver without saying so | −1 | a comment sharing a 6-word run with the MAME driver, in a module that does not declare a translation; standard license notices (GPL, LGPL, BSD, MIT, Apache) do not count | Text carried over in a C++-to-HDL translation. Each item links to the MAME line it shares. |
| Cites MAME source | −0.5 | a MAME file, function or line reference | Using MAME as a reference is not the same as verifying against it, hence the low weight. A `.cpp` file named without the word MAME counts only when it can be MAME's: not a file of the core's own repository (unless MAME has a file of that name), not a testbench or generator (`tb_…`, `gen_…`, `…_ref.cpp`), not the MiSTer Main's (`user_io.cpp`, `menu.cpp`, …), and not in a comment naming another emulator such as Daphne. |

## Combining

- **Diminishing returns.** Within a module (one source file), each rule adds its points
  × log2(1 + times it fired): the tenth routine citation adds far less than the first.
- **Module position** = (hardware points + 1) / (all points + 2), from 0 (MAME) to 100 (hardware).
- **Core position** = the average over modules that contain statements, weighted by module size.
  The readme and the shipped documentation files each count like a quarter of the code.
- **Coverage** = the share of the core's own code that contains any statement. Modules with no
  statements are left out of the average, not counted as 50/50.
- **Confidence** from the total weighted points: under 5 insufficient (no needle), under 20 low,
  under 60 medium, otherwise high.
- **Reading**: under 40 "mostly MAME", over 60 "mostly hardware", otherwise "both".

## What is excluded

- HDL files the build does not compile: only the files named by the core's Quartus project (or,
  for JTCORES, its `cfg/files.yaml`) are the core's code. Side folders of notes, experiments or
  another board's variant are not read.
- The MiSTer framework (`sys/`), release builds, and shared libraries (CPU cores such as T80,
  fx68k, TG68K; sound chips such as jt12, jt6295, jt5205; jtframe), including the MiSTer
  high-score saver whether it sits in a `highscore/` folder or as a single `hiscore.v`.
- ROM file names: MiSTer uses MAME's ROM sets by design, so matching names prove nothing. Readme
  sentences about ROM sets, MRA files or zips are skipped for the same reason.
- Memory addresses: a correct core must share them with any correct emulator.

## Closed-source cores

Coin-Op Collection cores get no reading and no needle: the method needs source code. Where the team
has published hardware research for a core's board (its Development-Documentation repository:
schematics, PCB layouts, board photos), that material is listed beside the core with links, and the
open-source components the team built (Development-Modules) are listed once for the group.

None of it is scored or colored as hardware evidence, because it is one-sided by construction. For
an open-source core every statement is visible, including the MAME citations nobody chose to show;
for a closed core only what the team chose to publish is visible, and anything pointing at MAME
stays private. Scoring it would lean every closed core toward hardware for that reason alone.
Components are not attached to individual cores either: matching them through the chips in MAME's
driver proved unreliable (a ROM checksum containing "468705" matched a 68705; one driver file covers
many boards), and even a correct match would not show that the closed core uses the component.

The same "source not published" state covers any build whose design is not public: a developer
database build with no repository behind it, and a build whose repository holds only builds or MRA
files and no HDL (the note beside it says which). JTCORES is the exception to the second case: a JT
core can take its HDL from a sibling core's folder, so an empty folder there does not mean the
source is private.

### Read from another platform's source

A MiSTer build whose own source is not published can still get a reading where its developer
publishes source for the same core on another FPGA platform. BAZSET publishes no MiSTer source, but
does publish the Verilog of its Analogue Pocket versions, and for several cores that folder is the
MiSTer core by the developer's own account ("My existing BAZSET MiSTer Diamond Run FPGA core is now
available on Analogue Pocket") or holds the MiSTer Quartus project it started from. The game logic
and its comments are the developer's public words about the same design, which is what this project
reads.

- The pairs are listed by hand in `data/adjacent_sources.tsv`, one line per build, and only where
  the developer's repository supports the pairing: the folder names the same ROM set, or its README
  says it is the MiSTer core. Names rarely match across the two repositories, and a wrong pair would
  put one core's statements on another, so nothing is paired by search.
- The same rules and points apply. The files read are those named by every Quartus project in the
  folder; a file kept in two project folders with identical contents is read once. Where a folder
  also holds another core's project, the list names the projects to read: BAZSET's Bonze Adventure
  folder carries a complete Rainbow Islands project (a different Taito board), which is not read as
  Bonze Adventure and is paired with BAZSET's Rainbow Islands build instead (that one is a MiSTer
  project kept in the Analogue Pocket repository; there is no Pocket version of it). The other
  platform's framework (`apf/`), the folders that repository keeps other people's code in
  (`vendor/`, `deps/`, `third_party/`) and other people's chip cores under their own names
  (`jt2610/`, `jt49/`, `jt680x/`, `tv80/`, `sn76489/`, `ika87ad/`) are left out, as `sys/` and the
  shared libraries are for a MiSTer core.
- The source is pinned to the last commit that changed the folder; there is no MiSTer build date
  to match it to.
- The row says "read from the developer's Analogue Pocket repository" beside the reading, on the
  results page and wherever the reading is shown, because the MiSTer build itself was not read:
  its platform code differs and its game logic may. A build with no such pair stays "source not
  published", and MiSTer source published later replaces the pairing by itself.
- Several of these cores are built on other people's open cores (a README names MiSTer-devel's
  Q*bert core, MiSTer-X's System 1 core, Jotego's framework and cores). As with a JTCORES core
  that compiles a sibling core's files, what the build compiles is what is read, whoever wrote it.

Inspecting the closed build itself was considered and rejected: whatever it showed would be our
inference rather than the developer's statement, and could not be linked line by line.

## Known limitations

- Only what developers write down is visible. A carefully verified core with few comments reads
  "not enough evidence"; a heavily commented core that documents its MAME sources reads as MAME.
- Only public statements count. Comments, decap photos, probe measurements, board traces and other
  evidence posted on private sites (Patreon and other subscriber-only pages, closed Discord
  servers) are not read: a reader cannot check them, and quoting them would republish them. Work
  done but not written into the public source does not move the needle, so the needle says where a
  core's public evidence points, not how accurate the core is.
- The code itself is not judged. Whether the logic follows the hardware's structure (gates,
  counters and timing as on the schematic) or software's (MAME's functions and state carried over)
  would say more than any comment, but deciding it means reading each core's design, which a
  pattern-matching tool cannot do across 440 cores. The two code-level signals the analysis does
  compute (identifiers shared with the MAME driver, MAME-style read/write handler names) are not
  scored: a correct core shares many register and signal names with a correct emulator, so a name
  match alone does not show which one was copied.
- A core without a Quartus project or `cfg/files.yaml` where the tool looks for one (JTFRAME-style
  repositories outside jtcores, such as jlrh's and arcfpga, and a few others) is still read from
  every HDL file in its folder. Each core's row says which rule applied.
- Builds not committed to their source repository are pinned approximately, to the newest commit on
  or before the build's date (Slop Cores, one MeatCores); each says so beside its commit.

## History

- **v0.16** — two changes.

  *Closed MiSTer builds read from the same core's source on another platform.* The operator asked
  what could be done for cores with no published source. Inspecting the builds themselves was
  rejected (our inference, not the developer's words). But BAZSET, whose 76 MiSTer builds were all
  "source not published", publishes the Verilog of its Analogue Pocket versions, and its READMEs
  tie several of those folders to the MiSTer cores. Builds paired by hand in
  `data/adjacent_sources.tsv` are now read from that source, with the normal meter and a label
  beside the reading (see "Read from another platform's source" above). On the 2026-12-15 run: 23
  builds (20 cores) are paired; 22 read mostly MAME (scores 22 to 38), Turtle Ship has not enough
  evidence, and 53 builds stay "source not published". Coin-Op Collection's Analogue Pocket
  repository holds builds only, so nothing changes there.

  *A quoted "verified on pcb" is MAME's annotation, not the developer's check.* Found in the Pocket
  source and then in cores already published: "12 MHz is PCB-verified — MAME annotates explbrkr's
  68000 as XTAL(12'000'000) "verified on pcb"" scored +2 as a check against the original PCB, and
  Seta Downtown's "the downtown.cpp sets carry no "verified on PCB" comment" did too while saying
  the opposite. 17 such items in 9 cores of the 2026-12-15 run no longer count as hardware checks.
  Six scores go down (Kaneko16 in two repositories 22 to 15, Shadow Force 28 to 20, Seta Downtown
  33 to 30, Psikyo 25 to 23, Seta 39 to 38); Raiden, Raiden II and Power Instinct keep their
  scores. No reading changes: all nine were already mostly MAME.

- **v0.15** — a difference from MAME counts as hardware evidence only when the sentence says where
  the core's version came from. Since v0.4 any "MAME doesn't model …" or "differs from MAME" scored
  +3, on the reasoning that a stated difference implies another reference. The operator's question
  about Konami Hornet showed where that fails: "the PPC403GA has a 2 KB instruction cache; MAME does
  not model it, so neither its size nor its timing is the chip's" describes the developer's own
  stand-in for something MAME leaves out. That is not MAME, but it is not the hardware either.

  Of the 211 differences in the 2026-12-07 run, 63 name their source (a schematic, the PCB or board,
  a recording, a datasheet or documentation, the game's own behaviour) or say MAME is wrong, and keep
  +3. 111 name none: gaps in MAME ("MAME ignores it"), output that differs in simulation ("diverged
  from MAME 21,817 instructions in"), design choices ("one source accumulator a sprite instead of
  MAME's per-tile restart"). They are now shown and not counted, as references MAME's driver also
  gives already are. A sentence that names a source and says it is missing or guessed at does not
  count either: "the PCB's own wait states are not known (its PALs are undumped; MAME models none)".

  The other 37 agreed with MAME or were not about it, and no longer count as differences (most now
  count as a plain MAME citation, as other mentions of MAME do): "as MAME ignores
  it", "and so does this module", "MAME does not model it either", "it would mean diverging from
  MAME's own known-broken timing" (declining to differ), the mb88 "NOT MODELLED — NONE are gaps"
  list (what a core leaves out because MAME does), "0 of 1,049,344 pixels differ from MAME's decode"
  (a match that v0.4's exclusion missed in this wording), and Italian "sbaglia" (errs) without MAME
  beside it, which was firing on a serial link and on the FPGA failing timing. "Silicon" next to
  FPGA words is the FPGA's, not the arcade chip's.

  Re-scored on the same builds as the 2026-12-07 run (the old rules reproduce 586 of its 587 scores),
  82 scores move, all down, by a median of 4 points and at most 21; 9 readings change. "Both" to
  "mostly MAME": Hyprduel, Raiden, System 32, TaitoAsuka, Arcade-GingaNin, Arcade-Seta (ppriest),
  Arcade-TaitoGNET (shmupfan), ohmygod (decoryah). "Mostly hardware" to "both": Off the Wall. The
  needle reads only what developers write down; a developer who checked against the board and said
  so without naming it loses the credit, which the known limitations above already state.

- **v0.14** — MAME's side gains what a board's custom logic is emulated in, the core's side gains
  the files three Quartus projects list in another form, and two kinds of false "copied text" go.
  Found by structural-review batch 3, where a dozen reviewers could not compare a board's custom
  chips with MAME because MAME's model of them was not on the list, and NaughtyBoy's reviewer was
  handed a file list without the board in it.

  MAME files: a family header's split-out files (Pengo includes `pacman.h`; its video is
  `pacman_v.cpp`), and a custom chip's device in `src/devices/video` or `src/devices/sound`
  (the Atari vector generator, CDP1869, S14001A, X1-001, YMF271) when 15 or fewer MAME drivers
  use it. A standard part (AY-3-8910 in 435 drivers, MC6845 in 220) stays out: its FPGA
  counterpart is a shared library, outside the score on the core's side too. 241 cores gain MAME
  files.

  Core files: Quartus `SOURCE_FILE` assignments now count. NaughtyBoy, Phoenix and Pleiads list
  their whole board that way, so they were read as a T80 CPU and the framework; they gain 7 to 11
  files each and still read "not enough evidence", now as a reading of their board. A project that
  names a file in the wrong letter case finds it on Linux as Quartus does on Windows.

  Copied text: a chip's name from MAME's `DEFINE_DEVICE_TYPE` line is not text taken from MAME,
  as a game's title is not (v0.11). And a six-word run must have two words with letters in it.
  Runs of numbers were matching rulers, DIP-switch tables and timing diagrams, the board's own
  ones included: Salamander's GX400 video timing charts and the K052109 chip-select table in four
  JTCORES Konami cores were scored as copied from MAME. Numbers a core shares with MAME are mostly
  facts any correct implementation shares, like the memory addresses already excluded. 94 such
  items go; device files add 92 genuine ones (seta2's sprite arithmetic, SeibuSPI's YMF271 notes).
  On the same sources as v0.13, 54 scores move and 9 readings change: Bubble System, jtgrad3,
  jtparoda, jtriders and jtxmen "both" -> "mostly hardware"; SYSTEM10 and MegaSys1_A "mostly MAME"
  -> "both"; Joust2 and Salamander "both" -> "not enough evidence", the spurious items having been
  most of their evidence.

  Tool 0.15.1 fixes the first published v0.14 run (2026-11-02), which ran on Linux and missed
  files whose names differ in letter case: a readme spelled `Readme.md` or `README.MD` (62 cores)
  and a `.qip` a project names in the wrong case (SegaVICZ80's `TV80.qip`, CrystalCastles,
  PinballAction). The figures above were measured on Windows, where case does not matter, so they
  stand; the published page differed from them in 20 scores and 7 readings, which this restores.

- **v0.13** — the files a build is made from now include what they pull in, and two ways files
  went missing are fixed. Files a listed Verilog file brings in with `` `include `` count as the
  core's code (Druaga's `ioctrl.v` includes three more; MiSTer's generated `build_id.v` is
  skipped). A `cfg/files.yaml` section with a numeric name is quoted (`"1943":`), and the quotes
  made it look like a shared library, so five JTCORES cores built on 1943's modules (1943,
  Gunsmoke, Side Arms, Tiger Road, Trojan) were read without them. 29 cores gain files, most by
  one or two. MAME's side gains `src/mame/shared`, where device code several drivers use lives
  (`seibusound.cpp`, `taitosnd.cpp`, `ballysound.cpp`); a driver includes it by bare name, so the
  include walk never found it. 121 cores gain MAME files to compare against. Found by the first
  structural-review batch, whose reviewers were given the same file lists and reported modules the
  build uses, and MAME devices it emulates, that were not on them.

  **Stale source, fixed in the fetch step.** A core's source folder is named after the core, not
  the build, and the fetch only added files missing from it. So when a developer published a newer
  build, every file both builds share kept the OLD build's contents: the analysis read a mix of two
  versions, on the weekly job too, which keeps its working folder between runs. 73 cores were
  affected (Escape's Oct 19 build was read as its Sep 2 one). Each folder now records the commit it
  holds and is rebuilt from empty when that changes. Against the published results, on cores whose
  build did not change, 43 scores moved and 9 readings changed: these are corrections, the new
  numbers are the builds as published.

  "MAME is the secondary reference" now counts like "with MAME as the secondary reference" (v0.11):
  Escape's rewritten README says it in that form.
- **v0.12** — MAME's split-out driver files are compared too. The analysis found a driver's MAME
  files by following its `#include` lines, which never reaches the files that include the
  driver's header instead (`polepos_v.cpp`, `seibuspi_v.cpp`, `segas32_m.cpp`): MAME's video code
  was left out for 152 cores. Text a core shares with it now counts (163 more items, mostly
  comments quoting MAME's tilemap and mixer code), and 9 hardware references that MAME's video
  file already gives are now neutral. Only files named after the driver are added, so a sibling
  driver that reuses the header (`seibucats.cpp`) is not. 14 scores moved, by 1 to 8 points; no
  reading changed. Found by a structural-review pilot, where two reviewers had to open the
  missing files themselves.

- **v0.11** — after the Escape from the Planet of the Robot Monsters core's author replied that the
  core was checked against original PCBs, with MAME as a debugging aid. Its readme says so plainly
  and the rules missed it: "testing and benchmarking against an original dedicated cabinet and
  PCB" (the original or dedicated cabinet now counts as the original hardware; "my real cabinet"
  only weakly, since MiSTer users say it of the MiSTer in a cab), "Performance references are
  against actual machine gameplay, with MAME as the secondary reference" (now hardware-side), and
  "locked against real-cabinet captures". A game's own title is no longer text shared with MAME
  (Escape's header line matched the title in MAME's GAME() line), and "comparable to MAME's
  without assuming" is not a kept MAME assumption. Escape moved from 32 (mostly MAME) to 44
  (both); two other cores moved by one point.

- **v0.10** — after a core author's reply that comments saying "not MAME" were counted as MAME
  statements. v0.9 had fixed the plain "…, not MAME" form; his own Irem cores showed more. Files
  named under a core's own tool folders (`sim/alu.cpp`) are the developer's, also where the same
  name appears bare (`alu.cpp::kDiv`): ten of Irem M72's simulator references were scoring as
  MAME citations. "MAME is NOT the oracle for …", "MAME doesn't update these flags, but
  documentation says it should" and "MAME's model is not a model of this circuit" depart from
  MAME; "NOT MAME's … approximation" rejects the approximation rather than keeping it. MAME's
  input-port and DIP-switch definitions copied into a comment (`PORT_DIPNAME`, `PORT_BIT`) no
  longer count as shared text: they document the game's settings, which any correct core shares.

- **v0.9** — a sweep for misclassified statements rather than one fix at a time. Readmes are read
  as paragraphs, as comments have been since v0.6: Tempest's "Use the supplied Tempest MRA with the
  matching MAME / Tempest Rev 3 ROM set" was split at the line break and scored as verified against
  MAME, the one line that made Tempest "mostly MAME" against 13 hardware statements. The MiSTer
  high-score saver (`hiscore.v`, in 85 cores) is framework, like the `highscore/` folder already was;
  its "MAME hiscore.dat support" line scored as a MAME citation. Comments that say something is
  *not* from MAME ("This follows the SCHEMATIC, not MAME", "rather than from MAME's") no longer
  count as citing it, and "the schematics document something MAME's model does not" and "MAME
  drivers get wrong" count as departures. On the hardware side, HDMI and scaler output are MiSTer
  context ("HDMI rotation: done, confirmed on hardware"), a Quartus or simulation netlist is not a
  board netlist, and "a PCB measurement should settle it" is not a measurement. 117 of 362 scores
  changed, 12 readings: Tempest and Robotron (mostly MAME to not enough evidence), Vastar, Bagman and
  Sega System 1+2 (likewise, their MAME evidence was the high-score line), Bosconian and Trio The
  Punch (mostly MAME to both), XSleena, Tutankham and jtkunio (both to mostly hardware), Arabian
  and Kangaroo (both to mostly MAME, 39, once the high-score module no longer averaged in).

- **v0.8** — a `.cpp` file name is no longer a MAME citation by default. Any `something.cpp` used
  to count, so Daphne's `lair.cpp` and `ldp1000.cpp` (Laserdisc Games), the developers' own
  testbenches (`sim/tb_r2crypt.cpp`), the MiSTer Main's `user_io.cpp`, and Astrocade's "Auto-generated
  by gen_votrax_roms.cpp" ROM tables all scored as citing MAME: 93 items in 24 cores. Files a core
  ships that MAME also has (DECO Cassette carries `decocass_m.cpp`) still count. Also: "a port of
  MAME's …" and "based on the … from MAME" now count as stated MAME sources, as "ported from MAME"
  already did; Astrocade's Votrax speech chip says both. 13 of 362 scores changed, one reading:
  Donkey Kong (not enough evidence to both, 47; its sound circuits say they are drawn from MAME's
  discrete models). Astrocade moved from 37 to 19 and Q*bert from 35 to 26, both still "mostly MAME".

- **v0.7** — standard license notices no longer count as text shared with MAME. Breakout's GPL
  header matched the one in MAME's `nl_breakout.cpp` and scored as eight copied comments; the
  canonical wording of the common notices is now removed from the comparison (a keyword filter
  would also have dropped real comments that mention a license). Two cores changed: Breakout
  (47 to 60, still not enough evidence) and Pong (56 to 62, both to mostly hardware).

- **v0.6** — comments are read as sentences instead of line by line. A sentence wrapped across lines
  used to lose its second half: Raiden II's "Until that is confirmed on hardware we / follow MAME"
  scored as hardware verification. Also: "unvalidated / unverified" and "until … confirmed" are
  negations; a PCB measurement whose figures MAME's driver already gives is neutral (Raiden II's
  "VSync 55.4859 Hz" is MAME's own note); "we follow MAME", "ground truth: MAME", "taken / carried
  over from MAME" and "From MAME src/…" count on the MAME side; the MiSTer's SDRAM, PLL and
  clock-domain crossings are FPGA context. Three older misfires fixed in the same pass: "dumped"
  alone ("data dumped via the NVRAM interface") is no longer hardware documentation, it needs a
  chip word beside it; "@ 0X" is a hex prefix, not a board location; "MAME ignores it, and so
  should we" agrees with MAME rather than departing from it. 10 of 443 readings changed: four
  JTCORES cores gained PCB measurements that had been split across lines, four cores gained stated
  MAME sources, and Seta Downtown, Kiki Kaikai, Dogyuun and Grind Stormer lost hardware credit they
  should not have had. Raiden II (spacestate1) moved from 35 to 25, still "mostly MAME".

- **v0.5** — only the files a build is made from count as the core's code: the files its Quartus
  project compiles (the `.qsf` and the `.qip` files it includes), or for JTCORES the files its
  `cfg/files.yaml` lists, including HDL taken from sibling cores (Paroda, Ninja). Side folders
  (notes, experiments, another board's variant) no longer count. 25 of 443 readings changed, mostly
  JTCORES cores that now include the sibling-core code they use.
- **v0.4** — hardware references cross-checked against MAME's driver (0 points when MAME already
  gives them; otherwise +0.5, was +1). "Real hardware" split out as a weaker rule; FPGA-context and
  negation vetoes; "differs from MAME" restricted to specific forms.
- **v0.3** — shipped documentation files counted; library/accessory files excluded; word-boundary
  fixes ("reported" is not "ported").
- **v0.2** — diminishing returns per module; modules without statements left out of the average.
- **v0.1** — calibration on seven cores.
