# Silver Waves · 银蓝大波浪

**作者 / Authors**　**Gan Gao** & **Ping Chen**　·　Blender 5.3　·　Hair 26　·　v1.0.0

[安装包 / Install ZIP](https://github.com/Tommysherif/Silver-Waves-Blender/releases/download/v1.0.0/silverwaves-1.0.0.zip)　·　[78 秒展示片 / Film](https://github.com/Tommysherif/Silver-Waves-Blender/releases/download/v1.0.0/Hair26_Vertical.mp4)　·　[发布说明 / Release notes](https://github.com/Tommysherif/Silver-Waves-Blender/releases/tag/v1.0.0)

Silver Waves 将指定的 Hair 26 波浪发型从一层网格重建为 **170,240 根可编辑发丝**。在 Blender 里，你可以单独梳开胸前或背后的头发，调节湿发成缕的程度，或者用侧风预设让长发飘起。头发与人物分离，转换全程离线。

Silver Waves rebuilds the original Hair 26 mesh as **170,240 editable strands** in Blender. Brush the front and back separately, gather damp strands into locks, or animate a breeze with four keyframeable controls. The hair stays separate from the character. All processing runs locally.

> **使用前请准备原版 `long wavy hair 3d model.glb`。** 安装包不含原始模型。仅支持下方列出的发型，人物可选。
>
> **Bring the original Hair 26 GLB.** This extension supports one specific hairstyle. Neither the required hair model nor the optional character is bundled.

![Original GLB on the left and the Silver Waves curves on the right](conversion.png)

**原始发壳与转换结果**　左侧为原始 GLB，右侧为插件生成的曲线。轻量模式保留 14,187 根发丝，方便预览。

**Before and after**　The original mesh is on the left. The converted curves are on the right. For a lighter preview, choose the 14,187-strand version.

![Natural, brushed and wet hair rendered with the installed extension](preview.jpg)

**插件实渲 / Extension renders**　自然、梳开、湿发 · Natural, brushed and wet.

**关于影片**　片头展示本插件的实际转换结果。后续片段也展示了制作工程中的转头碰撞、梳齿接触、局部湿发、随活动逐渐回绺及环绕灯光。公开版提供四个造型滑块和 10 秒关键帧演示。

**About the film**　The opening shows the actual conversion. Later shots include production scenes with collisions, comb contact, local wetness, gradual regrouping and orbiting lights. The extension provides four baked pose controls and a ten-second keyframe demo.

## 安装与使用

1. 从本仓库 **Releases** 获取 `silverwaves-1.0.0.zip`，保留压缩包。在 Blender 5.3 的「编辑 → 偏好设置 → 插件」右上菜单用「从磁盘安装」，选择这个 ZIP 并启用。
2. 进入物体模式。在 3D 视图按 **N**，选择 **Silver Waves → 从 GLB 生成**。也可从「文件 → 导入 → Silver Waves」进入。
3. 选取原始 `long wavy hair 3d model.glb`。有配套的 `bald woman 3d model (5).glb` 时，放在同一文件夹。使用「新摄影棚」会另建场景、相机与灯光。缺少人物文件时仍会生成头发。已有匹配的原点人物可用「当前场景」只导入发丝。
4. 选中新发丝，按 **F12** 看 Cycles 渲染。使用「胸前梳开」「后背梳开」「湿发」「侧风」滑块。悬停后按 **I** 插入关键帧。若想直接看变化，在尚未添加动画的头发上点「添加造型演示」，从当前帧开始播放 10 秒。
5. 普通电脑可先选「轻量」。做静态造型时取消「造型滑块」可节省内存。保存工程后，原生曲线和节点可独立使用。

**输入限制**　仅支持下列原版 GLB。改名不影响头发文件的内容核对，重新导出、改动顶点或选择其他同名模型会被拒绝。人物文件按固定文件名查找，如遇版本不符，可以关闭「配套人物」。包内不含这两个模型，请使用自己有权使用的副本。

**造型范围**　湿发会逐渐覆盖梳开状态，侧风会逐渐覆盖前两者。请先将其他滑块归零，逐个查看。扩展通过预计算姿态插值，提供简化的银蓝反光材质。展示片中的连续梳齿接触、活动与油润度驱动的回绺、局部湿度、人物绑定、碰撞解算和环灯动画属于制作工程。插值过程中没有逐帧碰撞或长度约束。

## Quick start

1. In **Blender 5.3**, use **Edit → Preferences → Add-ons → Install from Disk** with `silverwaves-1.0.0.zip` from Releases. Enable Silver Waves. The repository source archive has a different folder layout.
2. In Object Mode, use **File → Import → Silver Waves**. Choose the exact hair GLB listed below. Put the optional character beside it using the listed filename.
3. **New studio** creates a separate scene with lights and cameras. **Hair only** places curves at the matching character's original coordinates in the current scene. Choose **Light** for a faster preview. Press **F12** to render.
4. Select the curves, press **N** in the 3D View and open **Silver Waves**. Hover over a slider and press **I** to keyframe it. **Animate poses** adds a ten-second demo to hair without existing animation.
5. Wet blends over the two brush controls. Breeze blends over the result. This edition uses four baked states, interpolation and a simplified display material. The production film also shows custom motion, contact, local wetness, gradual regrouping and lighting from the artist's project.

## Supported files

| Input | SHA-256 |
|---|---|
| `long wavy hair 3d model.glb` | `07939ac9c259c94d356e514d980105a37708f5183ef65ebb8beb6a6c8553e591` |
| `bald woman 3d model (5).glb` (optional) | `3f0305424919346e3c5e6296e1ffa0cfc14f64af4b2b80a8ed5a3c6ee9c3e388` |

Only these exact file contents are supported. Re-exporting a GLB changes its fingerprint. Neither model is bundled. Use your own authorized copies.

## Build from source

Run in the repository root using Blender 5.3. The installable ZIP contains the manifest, Python files, license and the complete `blocks` folder.

```sh
blender --background --factory-startup --command extension validate silverwaves
blender --background --factory-startup --command extension build --source-dir silverwaves --output-dir .
```

The extension code is licensed under [GPL-3.0-or-later](silverwaves/COPYING). The input models are separate works. This repository includes the offline reader and precomputed style samples. It does not contain the author's generation tools, original project or input models.
