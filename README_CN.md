<table align="center"><tr><td align="center"><a href="showcase/concrete-robot.png"><img src="showcase/concrete-robot.png" width="82" alt="混凝土机器人"></a></td><td align="center"><h1><img src="lettering/wordmark.png" width="296" alt="PIFB-CQR"></h1></td></tr></table>

<p align="center"><a href="https://github.com/DeepUG-AI/PIFB-CQR#readme">🌐 English</a> | <a href="README_CN.md">🌐 中文</a></p>

<p align="center"><strong>预测超高性能混凝土抗压强度，并量化预测不确定性。</strong></p>

<p align="center"><img src="showcase/badges-zh.png" width="443" alt="UHPC · 28 天抗压强度 · 专家融合"></p>

<p align="center"><a href="reel/fusion-zh.gif"><img src="reel/fusion-zh.gif" width="100%" alt="三个专家的强度估计融合为 140.84 MPa"></a></p>

<p><img src="plates/note-robot.png" width="21" alt=""> 对同一组配合比，三个专家分别预测 140.22、141.14 和 140.72 MPa。按冻结的融合权重计算，预测强度为 <strong>140.84 MPa</strong>。这组演示配合比见<a href="example.csv">示例输入</a>。</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/zh-1.png" width="256" alt="从工程问题到试验数据">

<p align="center"><a href="showcase/Fig01.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig01.png"><img src="focus/engineering.webp" width="96%" alt="UHPC 抗压强度预测的工程背景。"></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>UHPC 抗压强度预测的工程背景。</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> 选择试配方案时，胶凝材料组成、纤维掺量和养护条件往往同时变化。PIFB-CQR 估计 28 天抗压强度及其预测区间，帮助工程人员判断哪些方案值得优先制样试验。</p>

<p align="center"><a href="showcase/Fig02.png"><img src="plates/fig02.webp" width="96%" alt="配合比、试验条件与抗压强度的分布。"></a><br><img src="plates/specimens.png" width="29" alt=""> <em>配合比、试验条件与抗压强度的分布。</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> 文献数据库的每条记录包含 24 项模型输入。1,360 条记录中，952 条用于建模，408 条用于历史评估。去除 51 条输入与建模集完全相同的历史记录后，得到下文用于检验泛化表现的 357 条记录。</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/zh-2.png" width="281" alt="如何利用重复配合比信息">

<p align="center"><a href="showcase/Fig04.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig04.png"><img src="plates/flow.webp" width="78%" alt="多专家融合与预测条件下的残差校准。"></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>多专家融合与预测条件下的残差校准。</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> 物理信息 TabPFN 分支使用工程特征，并对重复配合比的实测强度进行部分收缩；另外两个专家保留原始强度标签。三个专家融合后，再利用折外误差估计并校准每个点预测对应的区间半径。</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/zh-3.png" width="356" alt="强度预测与区间估计的实验证据">

<p align="center"><a href="showcase/Fig06.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig06.png"><img src="focus/fit.webp" width="96%" alt="三个评估集上的实测强度与预测强度。"></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>三个评估集上的实测强度与预测强度。</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> 与预定义的 27 个系统中表现最好的对照方法 SAGE-PB 相比，完整模型在训练折外、408 条历史记录及其 357 条子集上的汇总 RMSE 分别降低 <strong>4.46%、5.95% 和 5.21%</strong>。删除整个物理信息分支后，三个评估集上重复运行的平均 RMSE 分别上升 1.38%、2.16% 和 2.56%。</p>

固定点预测中心后，30 次内部重复评估中，自适应半径使 **90% 和 95% 水平的平均区间评分分别降低 8.77% 和 7.54%**，实测覆盖率分别为 90.18% 和 95.20%。在 357 条历史记录上，标称 90% 的自适应区间与固定区间覆盖率分别为 88.24% 和 89.92%。

<p align="center"><a href="focus/shap.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="focus/shap.png"><img src="focus/shap.webp" width="96%" alt="强度预测模型的全局特征贡献。"></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>强度预测模型的全局特征贡献。</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> 在用于解释的样本中，养护温度和纤维掺量的平均绝对 SHAP 值最大。右侧的归因分布进一步展示了同一变量在不同配合比中将预测推高或拉低的方向与幅度。</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/zh-4.png" width="306" alt="从强度预测到试配方案筛选">

PIFB-CQR 的核心是强度点预测及其不确定性估计。离线平台进一步将点预测用于单组查询、批量诊断、局部解释和目标强度约束下的配合比搜索。下列胶卷把这些环节串联起来。

<table><tr><th width="33%">预测与验证</th><th width="33%">区间与解释</th><th width="33%">筛选与材料影响</th></tr><tr><td><a href="reel/strength-zh.gif"><img src="reel/strength-zh.gif" width="100%" alt="受压试件与历史实测–预测强度"></a></td><td><a href="reel/uncertainty-zh.gif"><img src="reel/uncertainty-zh.gif" width="100%" alt="匹配的校准区间与全局 SHAP 贡献"></a></td><td><a href="reel/design-zh.gif"><img src="reel/design-zh.gif" width="100%" alt="目标配合比与成本–碳排放权衡"></a></td></tr><tr><td valign="top">单组强度预测与实测批次的拟合诊断。</td><td valign="top">研究中的区间校准、全局 SHAP 和单组 SHAP/LIME。</td><td valign="top">目标强度、可行试配及成本与碳排放的 Pareto 筛选。</td></tr></table>

<p align="center"><a href="showcase/Fig16.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig16.png"><img src="demonstration/platform-actions.webp" width="96%" alt="用于强度评估与试配筛选的离线平台。"></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>用于强度评估与试配筛选的离线平台。</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> 图中展示的是另一次 140.30 MPa 查询及一个 20 条记录的批次。界面给出各专家估计和固定半径参考区间，可查看批量拟合图、残差和泰勒图，并用分组 SHAP 和 LIME 解释单组预测。前述自适应区间对应论文的研究评估。</p>

在录制的 **140 ± 5 MPa** 筛选示例中，48 个候选配比有 45 个满足约束，其中 2 个在材料成本与生产阶段隐含碳排放上属于 Pareto 非支配方案。平台通过绝对体积平衡、配合比边界及训练数据支持度筛选候选，再将各材料用量分别乘以单价或生产排放因子并求和。用户可检验因子变化的影响并导出结果，用于选择试配方案。

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/zh-5.png" width="131" alt="数据与用途">

[下载完整数据集（Excel，1,754 条）](https://github.com/DeepUG-AI/PIFB-CQR/raw/refs/heads/main/UHPC_data.xlsx)

| 用途 | 记录数 | 来源 |
|---|---:|---|
| 模型开发与折外评估 | 952 | 公开文献，逐条引文见工作簿末列 |
| 历史评估 | 408 | 公开文献，逐条引文见工作簿末列 |
| 已训练模型的强度预测评估 | 394 | 本团队提供的试验数据 |

1,360 条文献记录共涉及 131 篇论文，数据集构建参考了 [Malik 等人的公开汇编 V2](https://doi.org/10.17632/czb7ww5pkz.2)。本研究用 394 组团队试验数据对冻结模型进行了探索性评估。

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/zh-6.png" width="131" alt="复核与预测">

在 Python 3.11 虚拟环境中运行以下命令：

```bash
python -m pip install numpy==2.4.6 pandas==2.3.3 openpyxl==3.1.5 scikit-learn==1.6.1
python reproduce.py
```

程序读取冻结的点预测中心，重新拟合区间模型，逐项核对上下界，输出覆盖率、宽度与区间评分，并依据完整模型的逐条预测，重算 394 条记录上的 RMSE 与 MAE。[四模型比较表](assessment_metrics.csv)列出了完整模型和三个专家的汇总指标。

审稿期间公开特征转换、专家建模、融合与校准的实现，以及研究数据和逐条预测结果。当前版本暂缓提供拟合后的 SAGE 回归系数、融合系数及 TabPFN、TabICL 检查点。用论文部署配置预测新配合比需另备这些文件。上述历史结果可直接用公开文件复核。

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/zh-7.png" width="131" alt="实现与许可">

[物理特征转换](features.py)、[点预测器](point_model.py)和[区间校准](intervals.py)分别对应方法中的三个计算环节。[区间配置](settings.json)给出了复核历史区间所需的参数。本仓库的 Python 代码采用 [MIT 许可](LICENSE)，公共数据和第三方模型权重适用各自的许可。
