# S0 内部打包及 VNCCS 审阅 · 2026-12-04
固定对象 macOS [1dfc5c4](https://github.com/linwenzhu/mygal/commit/1dfc5c4bd911ad814044c368b32173d004a36212)、Windows [e5259e7](https://github.com/linwenzhu/mygal/commit/e5259e7a4b3dbbf66bb43ab1003bc50d35124b0c)。依据提交文件与报告，未独立运行、目视/试听或核验实际 ZIP 字节。
## 已完成
Mac 371df0e 从 6e76047 提取10素材，预检10/10，保留原待审快照。批准记录称作者在 DSH 会话明确接受10项质量和仅内部使用，公开发行未批准（依据仓库记录，未见该会话原始输入）；8abf492 导入10项，test_only 保持，64 pytest、48 strict、5原生测试。干净固定工作树实际 SDK distribute mac/win，旧占位10项排除，包各10项新素材；解压 Mac 三进程32断言通过。ZIP 位于 Mac .local/build/final/，不在 Git。Windows SHA256 ac7868ce657600feea4745532a34ba100aa1249cf12bdd4e18b561e4d0c7f472；Mac 56680c69157fd3343d66b9b791ff6d80c4d3f1512c5f15e2cf3bb5decd1185c7。Windows 必须验同一 ZIP，旧临时核心测试不能替代。公开门禁仍阻断。
Windows e5259e7 补复现脚本、模型/去背哈希、许可分级及日志。VNCCS 3.4.4 安装、CharacterCreator/create/costume 配置探针成功，但 VNCCS Characters 目录仅 config，无 Sprites/Faces/Sheets；未实际跑通表情生成，原素材同种子 txt2img+共享 alpha，非局部编辑。许可依据不等于法律保证，公开发行仍待审。
## 调度
用户要求将表情差分补充专项前置至 S0。新增 W11 任务书，A 同种子/B 原生 VNCCS，必要时 C 独立 inpaint；固定底图/六表情、mask 外差异、作者总分、GPU耗时、真实 Ren'Py 切换。原生不可行如实报告，不冒充，替代方案需批准。隔离实验，不替换已批准包。Windows 并行验收 Mac 构建的 ZIP；Mac 保留交付，协助传输，不重复打包/加固。Codex 暂停；S0 最终门禁为同包双机实测与专项结论（原生或作者明确接受替代）。正式题材/公开发行仍未批准。
