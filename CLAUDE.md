# ICTera – skill search before every job

Applies to the main session and to every subagent you spawn.

1. Before starting any job (cards, clips, captions, hashtags, scheduling, video, audio, ads), call `SearchSkills` with 3–5 keywords describing the job. Hebrew and English keywords both.
2. If a relevant skill is found and enabled, load it with `Skill` and follow it. If it is found but not enabled, call `SuggestSkills` and tell the user in one line.
3. Always check `ictera-social` first for any ICTera social-media work, then `israeli-social-content` for Hebrew copy.
4. When you spawn a subagent (`Agent`), put in its prompt: the job, the skills you already found (names), and "run SearchSkills for your own sub-task before starting".
5. At the end of the job, add one line: which skills were used and which useful skill was missing.

Note: `SearchSkills` covers only the skills in the user's claude.ai account, not an external library.
