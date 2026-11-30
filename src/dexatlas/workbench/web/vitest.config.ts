import { defineConfig } from "vitest/config";

/**
 * 工作台的单元测试配置。
 *
 * 工作台前端以前没有测试框架，R-5（上传屏轮询把项目 failed 终态并入成功
 * 分支）这类映射回归没有拦截网。现在这里是真单测——跑的是 `src/` 里那个
 * 模块本身，不是源码里有没有某个字符串。
 *
 * 【环境为什么是 node】
 * 被测的 `uploadStatus.ts` 是无 DOM 依赖的纯逻辑，所以默认不开 jsdom：
 * 少装一个会坏的东西。真的需要渲染组件时，在那个测试文件头部单独开
 * `// @vitest-environment jsdom`。
 */
export default defineConfig({
  test: {
    environment: "node",
    include: ["src/**/*.test.ts", "src/**/*.test.tsx", "src/**/*.test.js"],
    reporters: ["default"],
  },
});
