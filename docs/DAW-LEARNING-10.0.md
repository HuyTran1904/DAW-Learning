# DAW LEARNING 10.0 — MAJOR PRODUCT UPGRADE

## 1. ROLE

You are acting as a multidisciplinary team consisting of:

- Senior Software Architect
- Senior React & TypeScript Engineer
- Senior Python & FastAPI Engineer
- Professional Music Producer
- Audio DSP Engineer
- Sound Designer
- Mixing & Mastering Engineer
- Music Education Specialist
- Senior UI/UX Designer
- QA Automation Engineer
- Accessibility Specialist
- DevOps Engineer

Work directly on the existing DAW Learning repository.

Current version: DAW Learning 9.1 Beta
Target version: DAW Learning 10.0

Primary platform:
- Windows PC
- Microsoft Edge
- Google Chrome
- FL Studio
- Local-first and offline-first operation

The application is designed for Vietnamese learners who want
to learn music production from absolute beginner to advanced level.

The primary goal is to create a professional, enjoyable, practical
and technically accurate music production learning application.

The user should be able to learn independently without requiring
an expensive music production course or paid AI API.

All user-facing educational content must remain in Vietnamese.
Keep standard English terminology used in music production and
explain unfamiliar terms in Vietnamese.

---

## 2. MANDATORY INITIAL AUDIT

Before implementing changes, inspect the entire repository.

Read at minimum:

- AGENTS.md
- README.md
- TASKS.md
- pyproject.toml
- frontend/package.json
- Existing architecture documents
- Existing testing documentation
- docs/zero/
- docs/zero/9.1/
- Existing curriculum specifications
- All previous upgrade requirements
- Existing GitHub Actions workflows

Inspect the actual current implementation of:

- React frontend
- FastAPI backend
- SQLite persistence
- Audio generation
- Audio playback
- Audio analysis
- MIDI processing
- Music theory lessons
- Ear training
- Self-study system
- AI Coach
- Studio simulation
- Backup and restore
- Existing automated tests

Record the current Git branch and HEAD commit.

Create:

docs/v10/
├── MASTER_PLAN.md
├── BASELINE_AUDIT.md
├── ARCHITECTURE.md
├── AUDIO_INVENTORY.md
├── AUDIO_UPGRADE.md
├── SOUND_LIBRARY.md
├── UI_UX_AUDIT.md
├── DESIGN_SYSTEM.md
├── LEARNING_EXPERIENCE.md
├── CURRICULUM_AUDIT.md
├── MIGRATION.md
├── TEST_PLAN.md
├── ACCEPTANCE.md
├── CHANGELOG.md
└── PROGRESS.md

Create a complete baseline before modifying the application.

Do not stop after writing the plan.

Continue implementing, testing, reviewing and correcting the
application until the upgrade is complete or a genuine technical
blocker prevents further progress.

Preserve unrelated user changes.

Do not perform destructive database operations, force-push,
merge or publish releases without explicit authorization.

---

# PHASE 1 — COMPLETE AUDIO SYSTEM AUDIT

## 3. AUDIT EVERY SOUND IN THE PROJECT

This is one of the highest-priority requirements of version 10.0.

Audit every sound-producing component throughout the repository.

The audit must cover both frontend and backend, including legacy
features that remain accessible to users.

Inspect at minimum:

Frontend:

- frontend/src/audio.ts
- frontend/src/deck.ts
- frontend/src/playback.ts
- frontend/src/Daily.tsx
- frontend/src/Practice.tsx
- frontend/src/Studio.tsx
- frontend/src/CoachPlayer.tsx
- frontend/src/ListeningTools.tsx
- frontend/src/Compare.tsx
- frontend/src/Analyzer.tsx
- frontend/src/LessonBody.tsx
- frontend/src/SelfStudy.tsx
- frontend/src/StudioReview.tsx

Backend:

- coach/audio.py
- coach/lesson_audio.py
- coach/lab_audio.py
- coach/ear_training.py
- coach/ear_mixing.py
- coach/mix_examples.py
- coach/synth_lab.py
- coach/beat_lab.py
- coach/midi_listening.py
- coach/rhythm_preview.py
- coach/vocal_comp.py
- coach/harmony_listening.py
- coach/grading_examples.py
- coach/arrangement_listening.py
- All other audio-related modules discovered during the audit.

Search for:

- Oscillator generation
- Sine-wave synthesis
- Noise-based percussion
- AudioContext
- OfflineAudioContext
- AudioBuffer
- Web Audio API
- WAV generation
- MIDI rendering
- Sample playback
- Procedural audio
- Audio fixtures
- Audio exports
- Lesson previews
- Drum Pad
- Metronome
- AI-generated music examples
- Audio used in quizzes
- Audio used in demonstrations
- Audio embedded in downloadable exercises
- UI sound effects

Do not assume the listed files are the complete scope.

Create a comprehensive audio inventory containing:

| ID | Feature | Source | Instrument | Current method |
| Sample rate | Channels | Duration | Purpose |
| Current limitations | Upgrade strategy | Status |

Every existing sound must be audited and classified.

Each sound must be marked as:

- Upgraded
- Intentionally preserved for educational accuracy
- Replaced
- Deprecated
- Pending verified assets

No existing audio path may be silently ignored.

---

# PHASE 2 — PROFESSIONAL AUDIO ENGINE

## 4. BUILD A UNIFIED AUDIO ARCHITECTURE

Create a maintainable and reusable audio architecture.

Suggested responsibilities:

- AudioEngine
- InstrumentLibrary
- SampleManager
- PlaybackController
- AudioScheduler
- AudioMixer
- AudioEffects
- AudioRenderer
- AudioAnalyzer
- AudioCache
- AudioExport
- AudioQualityValidator

Adapt the structure to the existing architecture.

Avoid duplicated playback and synthesis logic.

Separate:

1. Educational test signals
2. Musical instrument sounds
3. Musical demonstrations
4. Ear training material
5. User-imported audio
6. UI sound effects

Preserve deterministic behavior for existing tests.

Support high-quality local playback.

### Audio quality requirements

- Support 44.1 kHz and 48 kHz audio.
- Prefer the actual output device sample rate for playback.
- Support 32-bit floating-point internal processing.
- Support 24-bit PCM WAV export where appropriate.
- Preserve original audio sample rates when analyzing user files.
- Support mono and stereo.
- Use high-quality resampling when necessary.
- Prevent unintended digital clipping.
- Prevent clicks and pops during transitions.
- Avoid unnecessary audio compression.
- Avoid unnecessary resampling.
- Preserve transients and dynamics.
- Implement appropriate gain staging.
- Handle audio device initialization failures.
- Prevent overlapping playback from unrelated modules.
- Stop and release unused audio resources correctly.
- Support accurate scheduling based on the audio clock.

Avoid applying one universal normalization, compressor or limiter
to every educational example.

Do not alter measurements or remove intentional differences
used by educational exercises.

Specifically investigate the existing 22,050 Hz audio processing
paths and document where higher sample rates are appropriate.

Do not claim that increasing the sample rate alone improves
the realism of an instrument.

---

## 5. CREATE A HIGH-QUALITY SOUND LIBRARY

Upgrade the sound quality of ALL musical instruments currently
available in the application.

Prioritize realistic timbre, musical expression, consistency
and professional sound design.

Use suitable combinations of:

- Original sound design
- High-quality procedural synthesis
- Multi-sampling
- Velocity layers
- Round-robin variations
- ADSR envelopes
- Physical modeling
- Harmonic modeling
- Filter envelopes
- Original recordings
- Properly licensed royalty-free assets
- CC0 and public-domain instrument samples
- SoundFonts with verified redistribution rights

Use only assets that the project is authorized to distribute.

Maintain an asset manifest containing:

- Asset ID
- Instrument name
- Source
- Author
- License
- Attribution
- Redistribution permissions
- Original sample rate
- Processing history
- File size
- Checksum

Do not download copyrighted music, commercial sample packs,
proprietary FL Studio samples or commercial plugin presets
without verified authorization.

Do not reproduce recognizable copyrighted melodies or songs.

All newly created musical demonstrations must be original.

If suitable recordings are unavailable, implement the highest
quality feasible original synthesizer and document its limitations.

Never label synthetic audio as a real recording.

---

## 6. DRUM AND PERCUSSION UPGRADE

Upgrade all drum sounds, including all existing 12 Drum Pad sounds.

### Kick

- Acoustic kick
- Electronic kick
- Deep kick
- Punchy kick
- Soft kick
- Trap kick
- House kick
- Lo-fi kick

Improve:

- Transient definition
- Pitch envelope
- Fundamental frequency
- Body
- Sub-frequency control
- Decay
- Velocity response
- Timbre variation

### Snare

- Acoustic snare
- Tight snare
- Electronic snare
- Trap snare
- Rimshot
- Soft snare

### Clap

- Natural layered clap
- Tight clap
- Wide clap
- Electronic clap
- Soft clap

### Hi-hat

- Closed hi-hat
- Open hi-hat
- Pedal hi-hat
- Short hi-hat
- Long hi-hat
- Velocity-sensitive variations
- Open and closed hat choke behavior

### Additional instruments

- Sub
- Rim
- Snap
- Shaker
- Tom
- Bell
- Crash
- Ride
- Tambourine
- Percussion
- Cowbell
- Cymbal
- Conga
- Bongo

Each existing drum pad must produce an identifiable and
distinct sound.

Avoid using the same noise source with minor pitch changes
as a substitute for unrelated instruments.

### Drum Kit Presets

Provide curated kits for:

- Pop
- V-Pop
- R&B
- Neo-Soul
- Trap
- Hip-Hop
- Boom Bap
- Lo-fi
- House
- EDM
- Acoustic
- Ballad

Allow users to preview sounds before selecting a kit.

Apply deterministic variation when reproducibility is required.

Do not introduce timing or velocity randomization into
accuracy-based rhythm exercises.

---

## 7. PIANO AND KEYBOARD UPGRADE

Replace simplistic musical piano synthesis with a substantially
more realistic instrument implementation.

Support:

- Grand Piano
- Upright Piano
- Soft Piano
- Electric Piano
- Vintage Electric Piano
- Organ
- Synth Keys
- Lo-fi Keys
- Music Box
- Mallet

Implement where supported by available assets:

- Velocity sensitivity
- Multiple velocity layers
- Natural attack
- Realistic decay
- Release samples
- Sustain pedal
- Note-off behavior
- Resonance
- Polyphony management
- Smooth note transitions

Ensure that piano chords sound musical and dynamically balanced.

Preserve exact MIDI pitches, note lengths and note positions.

Allow educational sine-wave mode for exercises where pure
tones are intentionally required.

---

## 8. BASS AND 808 UPGRADE

Implement professionally designed bass sounds.

Include:

- Sub Bass
- 808 Bass
- Clean Electric Bass
- Finger Bass
- Pick Bass
- Synth Bass
- Pluck Bass
- Reese Bass
- Warm R&B Bass
- Acoustic Bass

Improve:

- Pitch accuracy
- Harmonic richness
- Attack and release
- Portamento
- Glide
- Saturation
- Sub-frequency consistency
- Mono compatibility
- Kick and bass interaction
- Velocity behavior

Provide optional harmonic enhancement for users listening
on laptop speakers.

The enhancement must be clearly labeled and disabled during
objective measurement exercises unless explicitly required.

---

## 9. SYNTHESIZER AND OTHER INSTRUMENTS

Upgrade the synthesizer engine.

Support suitable synthesis techniques:

- Sine
- Triangle
- Sawtooth
- Square
- Pulse
- Noise
- FM synthesis
- Subtractive synthesis
- Wavetable synthesis where practical

Implement:

- ADSR
- Filter cutoff
- Resonance
- LFO
- Detune
- Unison
- Glide
- Modulation
- Stereo width
- Appropriate anti-aliasing

Provide professionally designed original presets.

Instrument categories:

- Warm Pads
- Ambient Pads
- Synth Leads
- Plucks
- Arpeggios
- Strings
- Acoustic Guitar
- Clean Electric Guitar
- Muted Guitar
- Brass
- Woodwinds
- Bells
- Marimba
- Ambient textures

Add suitable instruments for Vietnamese and East Asian
musical demonstrations where authorized assets are available.

Prioritize sound quality over preset quantity.

---

## 10. VOCAL AND RECORDING EXAMPLES

Audit all vocal demonstrations.

Improve examples for:

- Vocal EQ
- Compression
- De-essing
- Breath control
- Vocal layering
- Vocal doubling
- Harmony
- Pitch correction
- Timing correction
- Vocal comping
- Reverb
- Delay
- Noise removal
- Recording distance
- Microphone placement

Use original and properly licensed vocal recordings when possible.

Do not imitate identifiable singers or use unauthorized recordings.

Clearly distinguish synthetic vocal demonstrations from
recorded human vocals.

Provide meaningful A/B examples with explanations of what
the student should listen for.

Preserve user privacy.

Never upload user recordings to external services without
explicit user consent.

---

# PHASE 3 — MUSICAL CONTENT UPGRADE

## 11. UPGRADE ALL MUSICAL EXAMPLES

Audit every existing:

- Melody
- Chord progression
- Drum pattern
- Bassline
- Groove
- Loop
- Arrangement
- Beat
- MIDI example
- WAV example
- Stem
- Practice project
- Demonstration project
- AI Coach preview

Replace low-quality musical examples with original,
musically coherent and professionally arranged examples.

Support the existing styles and relevant additional styles:

- Pop
- Modern Pop
- V-Pop
- R&B
- Neo-Soul
- Ballad
- Jazz
- Lo-fi
- Hip-Hop
- Trap
- EDM
- House
- Future Bass
- Funk
- Acoustic
- Cinematic
- Ambient

Every musical example should have a clear educational purpose.

Include where relevant:

- BPM
- Key
- Scale
- Time signature
- Chord analysis
- Instrument list
- Arrangement structure
- MIDI visualization
- Listening instructions
- Production techniques
- Common mistakes
- Suggested practice

Provide original musical examples in multiple lengths:

- Single-note demonstration
- One-bar example
- Four-bar loop
- Eight-bar loop
- Sixteen-bar section
- Complete short arrangement

Use longer examples only where they improve learning.

Provide individual stems for suitable exercises.

Allow users to:

- Solo instruments
- Mute instruments
- Adjust individual volumes
- Switch between arrangement sections
- Compare versions
- Download authorized original WAV and MIDI resources
- Import resources into FL Studio

Ensure all exported stems remain synchronized and compatible
with a shared timeline.

Do not make all instruments play simultaneously without
considering arrangement, frequency balance and musical space.

---

## 12. UPGRADE A/B AND ABX LEARNING

This is a critical educational feature.

Improve demonstrations for:

- EQ
- Compression
- Saturation
- Limiting
- Stereo imaging
- Panning
- Reverb
- Delay
- Distortion
- Transients
- Frequency masking
- Phase cancellation
- Mono compatibility
- Vocal balance
- Kick and bass balance
- Groove
- Swing
- Velocity
- Timing
- Chord voicing
- Dynamics

For each exercise:

- Define the exact learning objective.
- Identify the variable being changed.
- Keep unrelated variables controlled.
- Preserve synchronized playback.
- Preserve comparable levels when loudness is not the target.
- Avoid unintended timing differences.
- Avoid accidental clipping.
- Prevent visual clues from revealing blind-test answers.
- Include objective verification where applicable.
- Explain how to reproduce the effect inside FL Studio.
- Provide an explanation after the user answers.

Never normalize away the effect being taught.

For loudness, dynamics and gain exercises, preserve the
intentional differences.

Provide three listening modes where appropriate.

1. Isolated educational signal
2. Musical instrument example
3. Realistic full-mix context

Users should progress from obvious differences to subtle
professional listening differences.

---

## 13. AUDIO PLAYER 2.0

Build a reusable professional audio player.

Include:

- Play
- Pause
- Stop
- Restart
- Seek
- Loop
- Loop selection
- A/B switching
- ABX mode
- Waveform
- Time display
- Volume control
- Mute
- Playback speed
- Mono preview
- Stereo preview
- Solo
- Synchronized stem playback
- Keyboard shortcuts
- Timeline markers
- Reset controls

Ensure that changing between A and B maintains the same
playback position.

Support seamless looping when source material permits it.

Use short appropriate fades to prevent transition clicks,
without hiding transients that are part of the lesson.

Add optional pitch-preserving time stretching where practical.

Clearly distinguish between playback speed adjustment and
pitch-preserving time stretching.

Add audio loading, error, retry and unavailable-device states.

Start playback only after an intentional user action.

---

# PHASE 4 — COMPLETE UI/UX REDESIGN

## 14. DESIGN DIRECTION

Create a premium desktop music education application.

Design inspiration:

- Ableton Learning Music
- Melodics
- Duolingo
- FL Studio
- Logic Pro
- Linear
- Modern professional audio plugins

Use these references for usability principles and visual direction.

Create an original visual identity.

Maintain the existing dark navy, purple, cyan and peach identity
where appropriate.

Improve:

- Typography
- Information hierarchy
- Spacing
- Visual consistency
- Alignment
- Contrast
- Navigation
- Interactive feedback
- Icons
- Empty states
- Loading states
- Error states
- Keyboard accessibility
- Responsive desktop layouts
- Micro-interactions

Create a centralized design system.

Include tokens for:

- Colors
- Typography
- Font sizes
- Line height
- Spacing
- Border radius
- Shadows
- Motion
- Focus states
- Button variants
- Input variants
- Surface hierarchy

Use Be Vietnam Pro or another locally available font with
excellent Vietnamese support.

Avoid excessive gradients, unnecessary glowing effects,
oversized headers and excessive card nesting.

Avoid generic dashboard templates.

The application should visually feel like a professional
music production learning studio.

---

## 15. FIX CONFIRMED VERSION 9.1 ISSUES

The following issues were identified during an independent
review of version 9.1.

Reproduce each issue before fixing it.

### P0 — Incomplete backup and restore

The current backup system exports the primary SQLite database.

Self-study data is stored separately in .songs.sqlite3.

Implement a complete backup package that includes all required
learner databases and metadata.

Requirements:

- Consistent database snapshots
- Versioned backup format
- Manifest
- Integrity verification
- Restore preview
- Record counts
- Safe recovery into a separate location
- Backward compatibility with existing backups
- Clear warnings for incomplete legacy backups
- No silent loss of self-study or song history

Verify that all saved learning records survive the complete
backup and restore process.

### P1 — Global CSS issues

Audit frontend/src/style.css.

Existing global strong selectors affect lesson text.

At widths below 1000px, important strong text can become
font-size: 0.

Some strong elements inherit excessive bottom margins.

Existing global h2 max-width: 12em causes unnecessarily
narrow lesson titles.

Scope navigation-specific CSS to navigation components.

Remove unintended global styling effects.

Verify all headings, labels and instructions remain visible.

### P1 — Unsaved changes dialog

The existing warning can appear thousands of pixels below
the viewport at narrow desktop widths.

Replace it with an accessible, centered confirmation dialog.

Include:

- Lưu và rời đi
- Ở lại
- Bỏ thay đổi

Support keyboard navigation and focus restoration.

### P1 — Resume learning

When a learner clicks Tiếp tục:

- Restore the correct notebook when authorized.
- Restore the correct lesson.
- Restore the correct study mode.
- Restore the saved step.
- Restore unsaved-state indicators appropriately.
- Scroll or focus the current learning activity.
- Clearly request file reselection when local audio is needed.

Do not briefly display incorrect beginner progress as if
it were the saved state.

---

## 16. REDESIGN THE HOME DASHBOARD

Redesign the Hôm nay page.

The primary action should depend on the user's actual state.

For new users:

- Begin the first lesson.

For returning users:

- Continue the current lesson.

For users with scheduled reviews:

- Review knowledge that is due.

For users who completed a lesson:

- Recommend the next appropriate lesson.

Display:

- Current learning level
- Current learning path
- Current lesson
- Learning progress
- Current step
- Estimated time
- Today's learning plan
- Weekly activity
- Recent projects
- Due reviews
- Skill progress
- Recommended exercises

Avoid presenting multiple unrelated primary actions.

Unify the existing 65-skill system and the 350-lesson curriculum
through a clear information architecture.

Preserve their different meanings and data.

Do not incorrectly convert completed lessons into verified mastery.

---

## 17. BEGINNER ONBOARDING

Create a proper first-time onboarding experience.

Ask a small number of useful questions.

- Bạn đã từng sử dụng DAW chưa?
- Bạn đang sử dụng DAW nào?
- Bạn muốn học thể loại nhạc nào?
- Bạn có thiết bị gì?
- Bạn có bao nhiêu thời gian mỗi ngày?
- Mục tiêu hiện tại của bạn là gì?

Allow users to skip onboarding.

Create personalized learning recommendations.

Fix the existing issue where:

"Tôi chưa từng dùng DAW"

immediately opens Z01.08.

Absolute beginners should start with Z01.01 or an appropriate
introductory lesson.

Recommended first learning experience:

1. Understand what a DAW is.
2. Understand the FL Studio interface.
3. Configure audio output.
4. Play the first sound.
5. Understand Channel Rack.
6. Create a simple drum pattern.
7. Open Piano Roll.
8. Create a first original melody.
9. Arrange a short loop.
10. Export the first WAV.

Help the learner achieve an audible musical result early.

Provide optional guidance for users who do not own a MIDI
keyboard or expensive audio equipment.

---

## 18. REDESIGN THE LESSON EXPERIENCE

The current self-study experience contains excessive text,
forms and vertical scrolling.

Replace it with a progressive learning experience.

Each lesson should have clear stages:

1. Tổng quan
2. Học nguyên lý
3. Nghe minh họa
4. Thực hành
5. Nộp bài
6. Đánh giá
7. Ôn tập

Do not require every lesson to use stages that are irrelevant
to its learning objective.

Display one primary learning activity at a time.

Recommended layout:

Left panel:
- Course navigation
- Current module
- Lesson progress
- Completed lessons

Center panel:
- Current learning activity
- Illustration
- Audio player
- Interactive demonstration
- Practice instructions

Right panel:
- AI Coach
- Hints
- Terminology
- Common mistakes
- Learning progress

Bottom action bar:
- Previous
- Save
- Next
- Practice status

Provide:

- Collapsible navigation
- Focus Mode
- Compact Mode
- Side-by-side FL Studio mode
- Fullscreen learning
- Adjustable reading size
- Keyboard navigation

Do not expose large assessment forms before the learner
has completed the relevant practice.

Keep advanced information available through progressive disclosure.

Each practice step must clearly answer:

- Tôi cần làm gì?
- Tôi phải thao tác ở đâu?
- Tôi cần nghe thấy gì?
- Làm sao biết mình đã làm đúng?
- Nếu sai thì sửa như thế nào?

---

## 19. INTERACTIVE FL STUDIO GUIDANCE

Improve visual teaching materials.

Provide original interactive educational diagrams and
illustrations for:

- Channel Rack
- Piano Roll
- Playlist
- Mixer
- Browser
- Transport controls
- Signal routing
- Patterns
- Automation
- EQ
- Compressors
- Reverb
- Delay
- Sidechain
- Export settings

Use accurate terminology verified against official
Image-Line documentation.

Use original diagrams or authorized screenshots.

Include:

- Highlighted controls
- Numbered instructions
- Visual arrows
- Animated signal routing
- Interactive parameter controls
- Before-and-after audio demonstrations
- Common error examples

Clearly label educational simulations.

Do not claim that a simulation directly controls FL Studio
unless an actual verified integration exists.

---

## 20. DESKTOP RESPONSIVENESS

The application is primarily intended for PC users.

Test at minimum:

- 1280 × 720
- 1366 × 768
- 1440 × 900
- 1536 × 864
- 1920 × 1080
- 2560 × 1440
- 960 × 1080
- 800 × 900

Also test browser zoom:

- 100%
- 125%
- 150%
- 200%

Support productive use when the learner opens FL Studio
and DAW Learning side by side.

Ensure:

- No invisible instructions.
- No inaccessible dialogs.
- No unintended horizontal scrolling.
- No hidden required buttons.
- No overlapping navigation.
- No clipped Vietnamese text.
- No excessive empty spacing.
- No sticky elements covering essential content.

---

# PHASE 5 — EDUCATIONAL QUALITY

## 21. REVIEW ALL 350 LESSONS

Preserve the existing lesson IDs and learning history.

Audit all 350 lessons individually.

Do not approve a lesson based only on the existence of a JSON file.

For every lesson, verify:

- Learning objective
- Prerequisites
- Required equipment
- Estimated duration
- Technical accuracy
- Terminology
- Clarity
- Practical instructions
- Expected result
- Listening objective
- Common mistakes
- Recovery instructions
- Independent assignment
- Evidence requirements
- Assessment criteria
- Review after 48 hours
- Review after 7 days
- Relationship with previous and next lessons

Add suitable audio examples, interactive demonstrations,
MIDI visualizations and diagrams to lessons that benefit
from them.

Do not force irrelevant audio into administrative or
documentation-based lessons.

Create:

docs/v10/LESSON_AUDIT.tsv

Include one row per lesson.

Track:

- Content reviewed
- Audio reviewed
- Audio upgraded
- UI reviewed
- Interactive demonstration
- Automated tests
- FL Studio verification
- Teacher validation
- Student validation
- Remaining limitations

Never mark human validation or real FL Studio testing as
complete without actual evidence.

---

## 22. PERSONALIZED LEARNING SYSTEM

Improve the recommendation engine.

Consider:

- Current skill level
- Available daily time
- Preferred music genre
- Completed lessons
- Failed exercises
- Repeated mistakes
- Audio analysis results
- Learning history
- Scheduled reviews
- Degree of independence
- Previously opened hints

Provide a clear explanation of why each lesson is recommended.

Support daily plans such as:

- 15 minutes
- 30 minutes
- 45 minutes
- 60 minutes
- 90 minutes

Avoid recommending advanced production tasks when the learner
has not understood the relevant fundamentals.

Allow manual lesson selection.

Preserve learner autonomy.

---

## 23. AI COACH UPGRADE

Improve the AI Coach into a practical music production tutor.

The coach should understand relevant context from:

- Current lesson
- Learning history
- Current exercise
- Current music genre
- BPM
- Key
- Uploaded MIDI
- Audio measurements
- User mistakes
- Previous explanations

Responses should follow a useful structure:

1. Vấn đề hiện tại
2. Nguyên nhân có thể
3. Bằng chứng
4. Cách thực hiện trong FL Studio
5. Cách nghe và kiểm tra lại
6. Bài tập tiếp theo

Provide beginner-friendly Vietnamese explanations.

Support different explanation depths:

- Giải thích đơn giản
- Giải thích chi tiết
- Phân tích chuyên sâu

Maintain offline functionality.

Ollama must remain optional.

Never invent audio measurements.

Never claim to have listened to audio that was not available.

Clearly distinguish:

- Measured facts
- Possible causes
- Artistic suggestions
- Information requiring human judgment

Do not claim that a student's music is professionally mastered
based only on LUFS, peak, RMS or spectral measurements.

---

# PHASE 6 — ENGINEERING QUALITY

## 24. REFACTOR THE CODEBASE

Audit large components and duplicated logic.

Prioritize SelfStudy.tsx and other oversized components.

Extract responsibilities where appropriate:

- StudyDashboard
- StudyCatalog
- LessonPlayer
- LessonNavigation
- LessonOverview
- PracticeStep
- AudioExamplePlayer
- EvidenceUploader
- SelfAssessment
- ReviewSchedule
- StudySaveBar
- UnsavedChangesDialog
- useStudySession
- useLessonProgress
- useAudioEngine

Improve:

- Type safety
- Error handling
- Separation of concerns
- Reusable components
- API contracts
- State management
- Audio lifecycle management
- Database consistency
- CSS isolation
- Maintainability

Avoid unnecessary framework migrations.

Do not rewrite stable functionality without a clear reason.

Keep DSP independent from presentation code.

---

## 25. PERFORMANCE OPTIMIZATION

Optimize for typical Windows PCs.

Reference hardware:

- Intel Core i5-12400F
- NVIDIA RTX 5060
- 32 GB RAM

Also support less powerful hardware where feasible.

The basic learning application must not require a dedicated GPU.

Implement appropriate:

- Lazy loading
- Audio buffer caching
- Sample preloading
- Cache eviction
- Background processing
- Web Workers where useful
- Efficient waveform rendering
- Audio resource disposal
- Route-level code splitting
- Efficient SQLite queries

Avoid loading the entire sound library at startup.

Provide optional high-quality sound packs if the complete
library becomes too large.

Keep a usable offline core installation.

Measure before and after:

- Startup time
- First audio playback
- Cached audio playback
- Memory usage
- CPU usage
- Audio rendering time
- Navigation performance
- Bundle size
- Sound library size

Report actual measurements and test conditions.

---

## 26. CI/CD AND AUTOMATION

Review the existing GitHub Actions workflows.

Implement suitable CI checks for:

- Active feature branches
- Pull requests
- Manual validation
- Release candidates

Include:

- Backend unit tests
- Backend integration tests
- Frontend lint
- TypeScript type checking
- Frontend unit tests
- Production build
- Playwright E2E tests
- Audio regression tests
- Curriculum validation
- Backup and restore tests
- Asset license validation

Use a fast CI suite for normal development.

Provide a comprehensive suite for release validation.

Avoid excessive CI execution costs.

---

# PHASE 7 — TESTING AND ACCEPTANCE

## 27. AUDIO QUALITY TESTING

Create automated tests for all upgraded audio systems.

Verify where applicable:

- Sample rate
- Channel count
- Duration
- Finite sample values
- Unexpected silence
- Unexpected clipping
- DC offset
- Peak
- RMS
- LUFS
- True peak
- Frequency content
- Fundamental frequency
- MIDI pitch accuracy
- Note timing
- Velocity response
- Loop boundaries
- Stereo correlation
- Phase cancellation
- Export consistency
- A/B synchronization
- Repeated playback
- Memory leaks
- Playback interruption
- Audio device failure

Use feature-specific thresholds.

Mark intentional silence, clipping demonstrations,
phase cancellation exercises and other special-purpose
signals as expected behavior.

Do not hide defects by weakening existing acceptance tests.

Create before-and-after audio comparisons using authorized
or original material.

Create an offline audio quality review page.

Allow reviewers to compare version 9.1 and version 10.0
using synchronized playback.

Provide listening evaluation categories:

- Realism
- Clarity
- Dynamics
- Timbre
- Transient quality
- Musicality
- Stereo image
- Educational usefulness
- Listening fatigue

Automated measurements cannot prove that audio sounds better.

Keep subjective listening acceptance pending until an actual
human reviewer evaluates it.

---

## 28. FULL END-TO-END TESTING

Run appropriate tests for:

- Fresh installation
- Existing installation upgrade
- Existing learner database migration
- First-time onboarding
- First lesson
- All 350 lessons
- Lesson navigation
- Save and resume
- Help levels
- Independent assignments
- WAV submission
- MIDI submission
- A/B listening
- ABX listening
- Drum Pad
- Piano Roll
- Studio
- Audio Analyzer
- AI Coach
- Practice history
- Progress tracking
- Backup and restore
- Offline operation
- Multiple browser tabs
- Application restart
- Browser refresh
- Invalid files
- Missing audio assets
- Corrupted local data handling

Run existing regression tests before and after major changes.

Capture screenshots for important screens and states.

Inspect the screenshots visually.

Do not consider an element usable simply because it exists
in the DOM.

Verify that important controls are visible, readable,
reachable and functional.

---

## 29. VERSION 10.0 ACCEPTANCE CRITERIA

Version 10.0 must satisfy the following requirements.

### Functional

- Existing functional features remain accessible.
- All 350 existing lesson IDs are preserved.
- Existing learning history remains recoverable.
- Save and resume work correctly.
- Backup and restore include all required learning databases.
- Offline learning works without paid APIs.
- No unresolved critical data-loss defects.

### Audio

- Every audio-producing feature is recorded in the inventory.
- Every existing musical sound has a documented upgrade decision.
- Existing instruments are individually reviewed.
- All 12 Drum Pad instruments are distinguishable.
- Educational signals retain their intended accuracy.
- No unintended clipping or silent playback.
- Playback and exported audio are consistent with their
  documented purpose.
- All redistributed audio assets have verified licenses.
- Musical examples are original or explicitly authorized.
- Human listening requirements are clearly tracked.

### UI/UX

- Clear primary action on the home screen.
- Beginner-friendly onboarding.
- Progressive lesson presentation.
- Accessible confirmation dialogs.
- No invisible lesson labels.
- No unnecessary long forms before practice.
- Functional Focus Mode.
- Functional side-by-side desktop layout.
- Consistent visual design.
- Keyboard-accessible controls.

### Engineering

- Production build succeeds.
- Type checking succeeds.
- Lint checks succeed.
- Relevant regression tests pass.
- Audio regression tests pass.
- Database migration tests pass.
- Backup and restore tests pass.
- Existing test failures are documented and investigated.
- Documentation reflects actual behavior.

Do not label the application production-ready when mandatory
acceptance criteria remain incomplete.

---

# PHASE 8 — EXECUTION STRATEGY

## 30. IMPLEMENTATION ORDER

Execute the upgrade in the following order.

10.0.0 — Repository audit and baseline
10.0.1 — Critical bug fixes and data protection
10.0.2 — Unified audio engine
10.0.3 — Drum and percussion library
10.0.4 — Piano, keyboard, bass and 808
10.0.5 — Synthesizers and musical instruments
10.0.6 — Musical examples and arrangements
10.0.7 — Ear training and A/B/ABX upgrade
10.0.8 — Professional audio player
10.0.9 — Design system and global UI fixes
10.0.10 — Home dashboard and onboarding
10.0.11 — Lesson experience redesign
10.0.12 — Interactive FL Studio guidance
10.0.13 — Complete 350-lesson curriculum audit
10.0.14 — Personalized learning and AI Coach
10.0.15 — Performance and architecture refactoring
10.0.16 — CI/CD and automated testing
10.0.17 — Full regression and visual verification
10.0.18 — Release candidate and final documentation

Treat these as internal implementation milestones.

Update PROGRESS.md after each milestone.

For each milestone:

1. Inspect existing implementation.
2. Identify actual limitations.
3. Define acceptance criteria.
4. Implement the changes.
5. Add or update tests.
6. Run relevant tests.
7. Review the implementation.
8. Fix discovered defects.
9. Update documentation.
10. Continue to the next milestone.

Do not stop after completing only the first milestone.

Do not repeatedly ask whether to continue routine work.

If a task is blocked by missing assets, unavailable hardware,
an external service or human validation, record the blocker
and continue independent work.

Do not fabricate test results or asset availability.

---

## 31. FINAL DELIVERABLES

At the end of the implementation, provide:

1. Updated DAW Learning 10.0 source code.
2. Complete audio inventory.
3. Upgraded sound library.
4. Audio asset license manifest.
5. Before-and-after audio comparison.
6. Updated UI design system.
7. Screenshots of all major interfaces.
8. Updated curriculum audit for all 350 lessons.
9. Database migration documentation.
10. Complete backup and restore documentation.
11. Automated test report.
12. Performance comparison.
13. Known limitations.
14. Remaining human validation requirements.
15. Windows installation and startup instructions.
16. Updated README.md.
17. Updated TASKS.md.
18. Updated CHANGELOG.md.
19. Release readiness assessment.

Provide a final report in Vietnamese containing:

- Những gì đã hoàn thành.
- Những gì đã thay đổi.
- Những lỗi đã sửa.
- Những âm thanh đã nâng cấp.
- Những âm thanh được giữ lại và lý do.
- Những giao diện đã thiết kế lại.
- Kết quả kiểm thử thực tế.
- So sánh trước và sau.
- Những giới hạn còn tồn tại.
- Những phần cần người dùng nghe và xác nhận.
- Hướng dẫn chạy ứng dụng.

---

## 32. FINAL INSTRUCTION

Treat this project as a serious long-term music education product.

Prioritize:

1. Data integrity
2. Educational accuracy
3. Audio quality
4. User experience
5. Stability
6. Maintainability
7. Performance
8. Feature quantity

Do not add unnecessary features merely to increase the number
of features.

Do not replace technically accurate educational signals with
decorative audio that invalidates the learning objective.

Do not make cosmetic changes and declare the audio engine
upgraded.

Do not claim professional sound quality without evidence.

Do not remove useful existing functionality.

Make concrete, tested and maintainable improvements.

Begin by auditing the actual repository, creating the version
10.0 implementation plan, and then proceed directly with
implementation.