# W04 首轮模型选择

2026-12-04。这是组件选择与授权核查记录，真实生成通过与否另见验收报告。

| 候选 | 取舍 |
|---|---|
| Anima | 已读官方模型卡及 VNCCS 指引。需要独立 diffusion、Qwen 编码器与 VAE；当前 6 GiB 显存、16 GiB 系统内存下先减少组件和变量，首轮不下载。商业游戏美术有官方明确允许的情形，但不能将此扩大为任意模型托管、分发许可。 |
| 官方 Illustrious XL v0.1 | 选用原作者未混模的早期版本，单 checkpoint 包含 UNet、CLIP 编码器和 VAE。兼容 ComfyUI SDXL 标准节点，VNCCS 同样有 Illustrious 路径。先用 CPU 卸载进行单图、面部遮罩局部编辑。 |
| VNCCS ILFlatMix / 其他混模 | 不下载。上游 MODEL_LICENSES.md 记录部分混模来源许可未确认，不用模型集合的 Apache 标签替代原始组件许可。 |
| Qwen-Image-2.1 / FLUX Klein 9B | 首轮不下载；体积和显存负担更高，而且本地权重商业使用与输出权利须分开判断。 |

## 已选 checkpoint

- 发布者：OnomaAIResearch。
- 仓库：<https://huggingface.co/OnomaAIResearch/Illustrious-xl-early-release-v0>。
- 固定 revision：`dca0dac303e6dc4b0c31d8001bc685b89b5d0204`。
- 文件：`Illustrious-XL-v0.1.safetensors`，6,938,040,760 bytes。
- 发布端 LFS SHA256：`3e15ba00387db678ab4a099f75771c4f5ac67fda9e7100a01d263eaf30145aa9`。下载后必须与本地哈希核对。
- 本地权重：`F:\MyGal-AI\models\Illustrious-XL-v0.1.safetensors`，不进 Git。
- 许可证：[Fair AI Public License 1.0-SD](https://freedevproject.org/faipl-1.0-sd/)；另存作者 [TERM_OF_USE](https://huggingface.co/OnomaAIResearch/Illustrious-xl-early-release-v0/blob/dca0dac303e6dc4b0c31d8001bc685b89b5d0204/TERM_OF_USE)。许可证允许在条件内使用模型，输出不受该模型许可证覆盖；模型分发/网络服务义务与输出交付区分。
- 作者模型卡列出的上游为 `KBlueLeaf/kohaku-xl-beta5`。不新增混模或 LoRA；checkpoint 内嵌编码器、VAE 随该发布记录，并不据此声称已单独授予它们任意再分发权。生产环境不向游戏包分发这些权重。
- 输入参考：仅用本轮自己生成的测试角色和背景；不用第三方作品、真人照片或外部参考图。
- 输出默认 `quality_status: pending_author_review`。许可记录采用 `documented_conditions`，不等于作者已批准正式发行。

注意：作者模型卡还表达了不鼓励 monetization / closed-source 使用的立场，并要求衍生模型开放。该说明与许可证中输出条款需同时交给作者审阅。本轮是本地生产可行性测试，不把“模型代码开放”或“输出归属”单独当作正式商业发行的完整放行依据。最终许可状态保留 `pending_commercial_review`。

最终素材与工作流必须注明本次实际使用的权重哈希；下载进行中不算验证完成。
