// The poll loop's terminal decision, as a pure function the upload screen's
// effect calls on. Keeping it out of the React screen means it can be
// asserted on directly, by its return, instead of through a screen's timing.
//
// The one rule it encodes: a *failed* run is not a finished one. The back end
// records the real reason for a failure in the project's completeness errors
// (one entry per tool that could not run, "<tool>: <message>"), so a failure
// the browser just observed names that reason instead of showing a green
// "analysis finished". Only a *completed* run is a finished analysis.
import type { ProjectStatus } from "./api";

// The two terminal shapes the poll loop can end in. Structurally a subset of
// App.tsx's UploadPhase, so the result feeds setPhase directly.
export type TerminalPhase =
  | { kind: "done"; name: string; projectId: string; alreadyAnalysed: boolean }
  | { kind: "failed"; name: string; message: string };

/**
 * Decide the upload screen's next state from one poll tick's status.
 *
 * A non-terminal status — still `running`, `pending` or `analyzing` — returns
 * null: the analysis has not settled, so keep polling. A `completed` run ends
 * the wait in the `done` phase. A `failed` run ends it in the `failed` phase,
 * with the back end's own reason; a failure the back end recorded without a
 * reason still says *failed*, never "finished".
 */
export function terminalPhase(status: ProjectStatus, name: string): TerminalPhase | null {
  if (status.project.status === "completed") {
    return { kind: "done", name, projectId: status.project.id, alreadyAnalysed: false };
  }
  if (status.project.status === "failed") {
    const reasons = status.completeness.errors;
    return {
      kind: "failed",
      name,
      message: reasons.length
        ? reasons.join("; ")
        : "the analysis reported a failure but recorded no reason",
    };
  }
  return null;
}
