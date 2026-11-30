/**
 * 上传屏轮询终态判定的回归网（R-5）。
 *
 * 【这条缺陷】上传屏轮询项目状态时，旧实现把 `completed` 和 `failed` 一视
 * 同仁地并入成功分支——两者都进 `done`，绿 ✓ 显示「analysis finished:
 * <name>」，失败的 run 被报成成功。修法是让 `failed` 走 `failed` 分支，
 * message 取项目页已经会展示的 completeness.errors（后端逐工具记录的
 * 真实失败原因）。
 *
 * 【为什么测的是函数不是渲染】终态判定被提出成纯函数 `terminalPhase`
 * （uploadStatus.ts），它的入参出参就是「后端给什么状态、前端落到哪个
 * 分支」这件事本身。断言的是函数返回什么，不是屏上什么时候渲染出什么
 * 字——后者受 React 计时影响，前者一条都不受。
 *
 * 【拿掉修复看它变红】把 terminalPhase 里 failed 分支改回旧行为
 * （`completed || failed` 都返回 done），下面 4 个 failed 用例全红；把
 * message 的来源从 completeness.errors 改回固定成功文案，同样全红。
 */
import type { ProjectStatus } from "./api";
import { terminalPhase } from "./uploadStatus";
import { describe, expect, it } from "vitest";

type StatusOverrides = Omit<Partial<ProjectStatus>, "project" | "completeness"> & {
  project?: Partial<NonNullable<ProjectStatus["project"]>>;
  completeness?: Partial<NonNullable<ProjectStatus["completeness"]>>;
};

/** 一个满足 ProjectStatus 全字段的最小项目状态，按用例覆写需要的位。 */
function status(overrides: StatusOverrides = {}): ProjectStatus {
  const base: ProjectStatus = {
    project: {
      id: "p-1",
      apk_name: "sample.apk",
      apk_sha256: "abcdef0123456789",
      status: "completed",
      created_at: "2026-11-14T00:00:00Z",
      class_count: 3,
      method_count: 7,
      call_site_count: 2,
      call_edge_count: 2,
      evidence_count: 1,
      missing_backends: [],
      truncated: false,
    },
    completeness: {
      complete: true,
      missing_backends: [],
      truncated: false,
      errors: [],
    },
    published_run: null,
    runs: [],
  };
  // Nested keys merge over the base so a partial override keeps the rest;
  // top-level keys that are objects (published_run) replace whole.
  return {
    ...base,
    ...overrides,
    project: { ...base.project, ...overrides.project },
    completeness: { ...base.completeness, ...overrides.completeness },
  };
}

describe("terminalPhase", () => {
  it("completed 进 done，不假装已经分析过", () => {
    const next = terminalPhase(status({ project: { status: "completed" } }), "sample.apk");
    expect(next).toEqual({
      kind: "done",
      name: "sample.apk",
      projectId: "p-1",
      alreadyAnalysed: false,
    });
  });

  it("failed 进 failed，message 是 completeness.errors 拼出的真实原因", () => {
    const next = terminalPhase(
      status({
        project: { status: "failed" },
        completeness: {
          complete: false,
          missing_backends: ["jadx"],
          truncated: false,
          errors: ["jadx: the decompiler could not finish", "androguard: the dex graph is empty"],
        },
      }),
      "sample.apk",
    );
    expect(next).toEqual({
      kind: "failed",
      name: "sample.apk",
      message: "jadx: the decompiler could not finish; androguard: the dex graph is empty",
    });
  });

  it("failed 且后端没留下原因时，说 failed，不说 finished", () => {
    const next = terminalPhase(
      status({
        project: { status: "failed" },
        completeness: { complete: false, missing_backends: [], truncated: false, errors: [] },
      }),
      "sample.apk",
    );
    expect(next?.kind).toBe("failed");
    expect(next).not.toEqual(
      expect.objectContaining({ kind: "done" }),
    );
    expect(next?.kind === "failed" ? next.message : "").not.toContain("finished");
  });

  it("R-5 的直接反证：failed 永远不进 done 分支", () => {
    for (const errors of [[], ["jadx: the decompiler could not finish"]]) {
      const next = terminalPhase(
        status({
          project: { status: "failed" },
          completeness: {
            complete: false,
            missing_backends: [],
            truncated: false,
            errors: errors as string[],
          },
        }),
        "sample.apk",
      );
      expect(next, "a failed run must not end in the done phase").not.toMatchObject({
        kind: "done",
      });
      expect(next?.kind).toBe("failed");
    }
  });

  it("running / pending / 未知状态都不终止轮询（返回 null）", () => {
    for (const state of ["running", "pending", "unknown-status"]) {
      expect(terminalPhase(status({ project: { status: state } }), "sample.apk")).toBeNull();
    }
  });
});
