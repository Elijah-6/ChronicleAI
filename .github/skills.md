# Agent Skills Definition

ChronicleAI must implement the following modular skills:

1. **Narrative Planner (LLM Skill)**:
   - Uses `qwen3.7-max` to generate structured JSON scripts.
   - Outputs: `scene_id`, `visual_prompt`, `narration_script`, `duration`.

2. **Video Orchestrator (API Skill)**:
   - Uses `happyhorse-1.1-t2v` via DashScope API.
   - Logic: Asynchronous submission -> Poll for `task_id` -> Download MP4 to `assets/`.

3. **Media Assembler (Editor Skill)**:
   - Uses `moviepy` or `ffmpeg` to concatenate clips.
   - Adds subtitles and background music (if not handled by HappyHorse).

4. **Workflow Supervisor**:
   - Manages state machine: `PLANNING -> GENERATING -> ASSEMBLING -> PUBLISHED`.
