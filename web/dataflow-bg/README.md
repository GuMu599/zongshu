# Dataflow Background

一套可以直接放进网站的「数据流地平线」背景，提供两种用法：

1. **视频循环版**（推荐）：10 秒、1920 × 1080、24 fps 的 MP4。字符持续下落/变化，下方沙丘的波峰、边缘光和地平线光晕都在动；首尾做了 0.75 秒交叉淡化，循环播放无明显接缝。
2. **Canvas 实时版**：静态背景图 + 一个无依赖的 Canvas 数据流组件。体积更小，数据密度/速度可调，适合希望实时变化的场景。

参考视频提供的只是**视觉方向**（点阵字符、数据雨、发光地平线、胶片颗粒）；成品是原创重绘，没有使用视频里的任何一帧或像素。

## 文件

```
dataflow-bg/
  video.html                            视频循环演示页
  index.html                            Canvas 实时版演示页
  styles.css                            演示页样式
  dataflow.js                           Canvas 数据流组件（无依赖）
  assets/
    dataflow-loop.mp4                   ｜ 10s / 1920×1080 / 24fps 主视频
    dataflow-loop-720.mp4               ｜ 720p 轻量版（移动端/低带宽）
    dataflow-loop-poster.webp           ｜ 首帧海报
    dataflow-bg.webp                    ｜ 2560×1440 淡纹理背景图（配 Canvas）
    dataflow-bg-1600.webp               ｜ 1600×900 轻量版
    dataflow-bg-textured.webp           ｜ 2560×1440 重纹理背景图（单独当静态图）
    dataflow-bg-textured-1600.webp      ｜ 1600×900
  README.md
```

## 本地预览

```bash
python -m http.server 8080 --directory web/dataflow-bg
```

- 视频版：`http://127.0.0.1:8080/video.html`
- Canvas 版：`http://127.0.0.1:8080/index.html`

## 视频版用法

最小结构：

```html
<div class="df-bg">
  <video
    class="df-bg__video"
    autoplay
    muted
    loop
    playsinline
    preload="auto"
    poster="/assets/dataflow-loop-poster.webp"
  >
    <source src="/assets/dataflow-loop.mp4" type="video/mp4" />
  </video>
  <span class="df-bg__shade" aria-hidden="true"></span>
</div>
```

```css
.df-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
  overflow: hidden;
  background: #040309;
}

.df-bg__video {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  pointer-events: none;
}

.df-bg__shade {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background:
    radial-gradient(ellipse 62% 48% at 50% 47%, rgba(4, 3, 10, 0.58), transparent 76%),
    linear-gradient(180deg, rgba(4, 3, 10, 0.28), transparent 26%, rgba(4, 3, 10, 0.12) 52%, rgba(4, 3, 10, 0.68));
}
```

注意：

- 必须保留 `muted` + `playsinline`，否则移动端浏览器通常不会自动播放。
- `poster` 让首帧立即出现，避免视频加载前黑屏。
- 视频是 10 秒循环，建议 `loop` 播放；不需要 JS。
- 需要暂停/播放按钮时，直接对 `<video>` 元素调用 `pause()` / `play()` 即可；演示页有实现。
- 演示页会在 `≤720px` 视口自动切到 `dataflow-loop-720.mp4`；手动接入时也可以按视口替换 `video.src`。

## 体积参考

| 文件 | 体积 |
| --- | --- |
| `dataflow-loop.mp4`（1920×1080） | 约 7.9 MB |
| `dataflow-loop-720.mp4`（1280×720） | 约 1.7 MB |
| `dataflow-loop-poster.webp` | 约 457 KB |

视频版只有首屏需要加载；配合 `poster` 可以先显示首帧，再用 `preload="metadata"` 或按需加载控制带宽。

## Canvas 版用法

```html
<div class="df-bg" data-dataflow>
  <img class="df-bg__image" src="/assets/dataflow-bg.webp" alt="" />
  <canvas class="df-bg__canvas" aria-hidden="true"></canvas>
</div>
<script src="/js/dataflow.js"></script>
```

完整 CSS（含接近地平线处的淡出遮罩）见演示页 `styles.css`；`dataflow.js` 会自动初始化所有 `[data-dataflow]`。

配置：

| 属性 | 默认 | 说明 |
| --- | --- | --- |
| `data-density` | `1` | 数据流列数 / 密度，约 `0.2–2` |
| `data-speed` | `1` | 整体速度倍率 |
| `data-opacity` | `1` | Canvas 整体透明度 |
| `data-field-opacity` | `0.58` | 底层字符场透明度（移动端自动再降） |
| `data-paused` | `false` | 设为 `"true"` 时不自动播放 |

```js
const bg = DataFlowBackground.init(document.querySelector('[data-dataflow]'), {
  density: 1.1,
  speed: 0.9,
});

bg.pause();
bg.resume();
bg.isPaused();
bg.destroy();
```

## 视频里具体动了什么

- **数据雨**：104 列连续数据流。每列在顶部持续生成新字符，字符以约 `45–99px/s`（1920 画面）向下落，单颗字符的可见时间约 `9–17s`，随年龄/下落距离缓慢变淡；新字符在顶部淡入，旧字符在接近地平线时淡出。字符不在原地高频闪烁，而是通过“顶部新生成、底部慢慢消失”保持连续变化。
- **沙丘波**：前后两层沙丘的波峰由多组正弦叠加并随时间改变相位/振幅，形成不断变化的波线；边缘光、宽幅雾光和沿波峰移动的高光都随之变化。
- **光效**：地平线光晕呼吸、右侧暖光移动、一条横向柔光带左右扫过、行星弧边缘光轻微脉冲；每帧还有细颗粒噪点和亮度微闪。
- **循环**：最后 0.75 秒与开头交叉淡化，首尾帧一致；按 `loop` 播放时不会看到硬切。

## 可访问性与性能

- 视频版没有 Canvas/JS 计算开销，H.264 硬解；页面隐藏时由浏览器自行处理。
- 演示页有 Pause / Play；`prefers-reduced-motion: reduce` 下默认暂停，用户可手动播放。
- Canvas 版默认尊重 `prefers-reduced-motion: reduce`，初始为静态帧；有 Pause / Play。
- Canvas 版的字符场预渲染成离屏 Canvas，每帧只做 2 次 `drawImage` + 少量数据流绘制；DPR 上限 2。

## 背景图说明

- `dataflow-bg.webp` 有意保留较淡的点阵纹理，把“动”的部分留给 Canvas；单独看是一张克制的氛围图。
- 如果只想用一张**静态图**、不想要视频/Canvas，用 `dataflow-bg-textured.webp`，点阵字符更密，更接近参考视频的静态质感。
- 图片 2560 × 1440，`object-fit: cover` 在常见桌面和手机比例下都能保留地平线。

## 说明

这是对参考风格的一次**重绘**，不是视频帧复用，也不是逐像素复刻。参考视频的核心是：

- 极细密的点阵字符铺满天空；
- 一条发光的深色地平线 / 行星弧；
- 胶片颗粒、低对比的粉紫暖色；
- 缓慢、持续的数据流动。

视频版把这四点做成了真正的逐帧动画；Canvas 版把它们拆成可调的图层，方便嵌到不同站点里。
