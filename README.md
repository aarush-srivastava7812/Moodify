# Moodify / Listening research

**Proposed scope · awaiting the owner’s decision · no application code**

**Next chat** · Read the [decision record and proposed first session](NEXT-CHAT.md) and [audience research and council verdict](AUDIENCE-RESEARCH.md). The latest proposal starts with a moment a listener has already tried to understand. The earlier technical tests remain separate.

A listener points to a moment and asks *why does that feel different this time?* Moodify should find a useful comparison, explain one audible difference in ordinary language, let the listener test it, and admit when the explanation fails.

Start with [the research and examples](RESEARCH.md) or [the proposed measures and experiment](METRICS.md).

The second pass compares [game scores and musical storytelling](STORY.md) with [research on learning, attention and composition](LISTENING-LAB.md). It proposes a new first test for storytelling. Does hearing one new fact change what a listener notices in an unchanged recording? The earlier impact test remains a separate option for testing the audio engine.

For the next decision, see the [implementation plan](IMPLEMENTATION-PLAN.md), [engineering readiness review](PREIMPLEMENTATION-REVIEW.md) and [pilot protocol](PILOT-PROTOCOL.md). The recommended first step is a blind comparison of one original musical idea, its returns and convincing near misses. All stages remain proposals.

Before deciding on R1, read the [proposed listener check and engineering safeguards](ENGINEERING.md). It asks whether a hand-picked comparison is useful, what could fool us and when to stop. The [Codex instructions](AGENTS.md) describe how to check library versions with Context7 and keep evaluation evidence separate.

## What a useful answer sounds like

> The second entrance might feel bigger because the low sound disappears just before it. The entrance itself stays the same in this comparison. Listen again with the low sound left in. Does the entrance still feel as big?

This is a hypothetical example. It requires an editable source with a clean low part. Even a negative result teaches us something. The change might come from the vocal entrance, the listener’s familiarity, or something we have yet to identify.

## Scope for a fresh start

- **One recording** keeps the full time line, source credits, version, provenance and permitted uses. Full length matters because an earlier event can change what a later event means.
- **One question** connects a target to a lead-in and a comparison. A phrase can overlap another phrase. Silence, an absent event and a return can be marked.
- **One explanation** separates measurements, a musician’s interpretation, an artist’s stated intent and a listener’s response. Preserve competing answers.
- **One test** changes a single feature where feasible, preserves the original and checks whether the predicted effect survives a blind comparison.
- **One way to learn** asks whether the listener can find or recreate the same relationship in another recording.

Recording credits and musical observations can stand even when an explanation fails. The eventual Song DNA should collect these linked moments across the piece, including contradictions and changes of role. A mashup, remix or prompt-driven edit can later use the same information to say which relationships it is trying to preserve.

## Decisions for the owner

1. Should the first test explain **groove** in an interlocking performance or **impact** at a return? My recommendation is impact with the identical arrival in both versions. It has fewer technical confounds.
2. Which recordings and practitioners can we actually involve? Start with one original or permission-cleared example. Select the wider set after it works.
3. What counts as a useful result? I recommend being able to predict and recreate the effect elsewhere. Recognising a louder version is a weaker test.

Hold off on choosing a model, automating all lyrics, generating a mood score, promising independent control of every role or building a new studio until this experiment is useful. The prototype can begin with manual marks and existing recordings. No implementation or user study has happened in this branch.

## Relationship to the old project

This is a separate local Git worktree on `codex/moodify-restart`, with independent history. The earlier project remains on `codex/b4-realtime-audio` at `d217817` at the time of this review. Its playback, tests and recorded failures remain valuable references. Reuse individual parts deliberately if the owner decides to proceed. The histories have no common ancestor, so moving work across later will require explicit copying or cherry-picking selected changes.
