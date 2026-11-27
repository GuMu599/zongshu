/* DataFlowBackground — a lightweight, dependency-free data-rain overlay.
   Renders a pre-composited glyph field plus falling data streams on a canvas.
   The still image behind it is intentionally separate so the effect can be
   dropped over any dark hero. */
(() => {
  "use strict";

  const FONT = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "#": ["01010", "01010", "11111", "01010", "11111", "01010", "01010"],
    "*": ["00000", "00100", "10101", "01110", "10101", "00100", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "<": ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
    ">": ["01000", "00100", "00010", "00001", "00010", "00100", "01000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00100", "00100"],
  };

  const WEIGHTED = [
    "0", "0", "0", "0", "0", "0", "0", "0", "0", "0",
    "8", "8", "8", "8", "8", "8", "8", "8",
    "S", "S", "S", "S", "S",
    "#", "#", "#", "#",
    "*", "*", "*",
    "+", "+",
    "/", "/",
    "<", ">",
    ":", ":", ".",
    "E", "F", "A",
  ];

  const COLORS = {
    cool: "#dbe6ff",
    pink: "#ffc6d8",
  };

  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
  const rand = (min, max) => min + Math.random() * (max - min);
  const pick = (list) => list[(Math.random() * list.length) | 0];

  const prefersReducedMotion = () =>
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function makeSprite(char, scale, color, dpr) {
    const w = 5 * scale;
    const h = 7 * scale;
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(w * dpr));
    canvas.height = Math.max(1, Math.round(h * dpr));
    const ctx = canvas.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = color;
    const rows = FONT[char];
    for (let y = 0; y < 7; y += 1) {
      for (let x = 0; x < 5; x += 1) {
        if (rows[y][x] === "1") {
          ctx.fillRect(x * scale, y * scale, scale, scale);
        }
      }
    }
    canvas.cssWidth = w;
    canvas.cssHeight = h;
    return canvas;
  }

  function readOptions(root, overrides) {
    const data = root.dataset;
    const options = {
      density: clamp(Number(data.density) || 1, 0.2, 2),
      speed: clamp(Number(data.speed) || 1, 0.2, 3),
      opacity: clamp(Number(data.opacity) || 1, 0, 1),
      fieldOpacity: clamp(Number(data.fieldOpacity) || 0.55, 0, 1),
      paused: data.paused === "true",
    };
    return Object.assign(options, overrides || {});
  }

  class DataFlowBackground {
    constructor(root, options) {
      this.root = root;
      this.options = readOptions(root, options);
      this.canvas =
        root.querySelector("canvas") ||
        (() => {
          const canvas = document.createElement("canvas");
          root.appendChild(canvas);
          return canvas;
        })();

      if (!this.canvas.dataset.dfCanvas) {
        this.canvas.dataset.dfCanvas = "true";
      }
      this.canvas.style.display = "block";
      this.canvas.style.width = "100%";
      this.canvas.style.height = "100%";
      this.canvas.style.opacity = String(this.options.opacity);

      this.ctx = this.canvas.getContext("2d");
      this.dpr = 1;
      this.w = 1;
      this.h = 1;
      this.tile = null;
      this.tileHeight = 0;
      this.streams = [];
      this.sprites = {};
      this.fieldSprites = {};
      this.raf = 0;
      this.lastTime = 0;
      this.elapsed = 0;
      this.running = false;
      this.paused = this.options.paused;
      this.reduced = prefersReducedMotion();
      this.visible = !document.hidden;
      this.ro = null;

      this.onResize = this.debounce(() => this.rebuild(), 180);
      this.onVisibility = () => {
        this.visible = !document.hidden;
        if (this.visible) this.start();
        else this.stop();
      };

      this.build();
      if (this.reduced && !this.options.forceMotion) {
        this.paused = true;
        this.drawStatic();
      } else if (!this.paused) {
        this.start();
      } else {
        this.drawStatic();
      }

      if ("ResizeObserver" in window) {
        this.ro = new ResizeObserver(this.onResize);
        this.ro.observe(root);
      } else {
        window.addEventListener("resize", this.onResize, { passive: true });
      }
      document.addEventListener("visibilitychange", this.onVisibility);
    }

    debounce(fn, wait) {
      let timer = 0;
      return (...args) => {
        window.clearTimeout(timer);
        timer = window.setTimeout(() => fn.apply(this, args), wait);
      };
    }

    build() {
      const rect = this.root.getBoundingClientRect();
      this.w = Math.max(1, rect.width);
      this.h = Math.max(1, rect.height);
      this.dpr = Math.min(window.devicePixelRatio || 1, 2);
      this.canvas.width = Math.round(this.w * this.dpr);
      this.canvas.height = Math.round(this.h * this.dpr);
      this.ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      this.tileHeight = Math.max(720, Math.ceil(this.h / 14) * 14);
      this.buildSprites();
      this.buildField();
      this.buildStreams();
      this.lastTime = 0;
    }

    rebuild() {
      this.build();
      if (this.paused || this.reduced) this.drawStatic();
    }

    buildSprites() {
      this.sprites = { cool: {}, pink: {} };
      this.fieldSprites = { cool: {}, pink: {} };
      Object.keys(FONT).forEach((char) => {
        this.sprites.cool[char] = makeSprite(char, 2, COLORS.cool, this.dpr);
        this.sprites.pink[char] = makeSprite(char, 2, COLORS.pink, this.dpr);
        this.fieldSprites.cool[char] = makeSprite(char, 1, COLORS.cool, this.dpr);
        this.fieldSprites.pink[char] = makeSprite(char, 1, COLORS.pink, this.dpr);
      });
    }

    buildField() {
      const tile = document.createElement("canvas");
      tile.width = Math.round(this.w * this.dpr);
      tile.height = Math.round(this.tileHeight * this.dpr);
      const ctx = tile.getContext("2d");
      ctx.scale(this.dpr, this.dpr);

      const cellW = 12;
      const cellH = 14;
      const margin = 24;
      const columns = Math.ceil(this.w / cellW) + 1;
      const rows = Math.ceil(this.tileHeight / cellH) + 1;
      const paint = (char, x, y, alpha, tint) => {
        const sprite = this.fieldSprites[tint][char];
        ctx.globalAlpha = alpha;
        ctx.drawImage(sprite, x, y, sprite.cssWidth, sprite.cssHeight);
      };

      for (let row = 0; row < rows; row += 1) {
        for (let col = 0; col < columns; col += 1) {
          if (Math.random() > (this.w < 600 ? 0.38 : 0.53)) continue;
          const char = pick(WEIGHTED);
          const tint = Math.random() < 0.18 ? "pink" : "cool";
          const x = col * cellW + rand(-3, 3);
          const y = row * cellH + rand(-3, 3);
          const alpha = rand(0.05, 0.2);
          paint(char, x, y, alpha, tint);
          if (y < margin) paint(char, x, y + this.tileHeight, alpha, tint);
          if (y > this.tileHeight - margin) paint(char, x, y - this.tileHeight, alpha, tint);
        }
      }

      // sparse dust flecks
      ctx.globalAlpha = 0.12;
      for (let i = 0; i < Math.round((this.w * this.h) / 9000); i += 1) {
        const x = Math.random() * this.w;
        const y = Math.random() * this.tileHeight;
        ctx.fillStyle = "#e8efff";
        ctx.fillRect(x, y, 1, 1);
      }
      ctx.globalAlpha = 1;
      this.tile = tile;
    }

    buildStreams() {
      const minCount = this.w < 600 ? 9 : 16;
      const maxCount = this.w < 600 ? 20 : 56;
      const count = Math.round(
        clamp((this.w / 42) * this.options.density, minCount, maxCount)
      );
      this.streams = [];
      for (let i = 0; i < count; i += 1) {
        const stream = {};
        this.resetStream(stream, true);
        this.streams.push(stream);
      }
    }

    resetStream(stream, initial = false) {
      const scale = 2;
      stream.scale = scale;
      stream.x = rand(-10, this.w + 10);
      stream.y = initial
        ? rand(-this.h * 0.3, this.h * 0.62)
        : rand(-this.h * 0.55, -30);
      stream.speed = rand(42, 148) * this.options.speed;
      stream.spacing = rand(17, 23);
      stream.length = Math.round(rand(11, 26));
      stream.alpha = rand(0.22, 0.58);
      stream.tint = Math.random() < 0.24 ? "pink" : "cool";
      stream.chars = Array.from({ length: stream.length }, () => pick(WEIGHTED));
      stream.phase = Math.random() * Math.PI * 2;
    }

    drawField() {
      if (!this.tile) return;
      const offset = ((this.elapsed / 1000 * 14.0 * this.options.speed) % this.tileHeight + this.tileHeight) % this.tileHeight;
      const ctx = this.ctx;
      ctx.globalAlpha = this.options.fieldOpacity * (this.w < 600 ? 0.62 : 1);
      ctx.drawImage(this.tile, 0, offset - this.tileHeight, this.w, this.tileHeight);
      ctx.drawImage(this.tile, 0, offset, this.w, this.tileHeight);
      ctx.globalAlpha = 1;
    }

    drawStreams() {
      const ctx = this.ctx;
      const maxY = this.h * 0.72;
      for (const stream of this.streams) {
        stream.y += (stream.speed * this.frameDelta) / 1000;
        if (stream.y - stream.length * stream.spacing > maxY || stream.y > this.h + 100) {
          this.resetStream(stream, false);
        }
        const tint = this.sprites[stream.tint];
        for (let i = 0; i < stream.length; i += 1) {
          const y = stream.y - i * stream.spacing;
          if (y < -20 || y > maxY) continue;
          const char = stream.chars[i % stream.chars.length];
          const sprite = tint[char];
          const fade = 1 - i / stream.length;
          const flicker = 0.9 + 0.1 * Math.sin(this.elapsed * 2.2 + stream.phase + i);
          if (i === 0) {
            ctx.globalCompositeOperation = "lighter";
            ctx.globalAlpha = clamp(stream.alpha * 0.42, 0, 1);
            ctx.drawImage(
              sprite,
              stream.x - 4,
              y - 4,
              sprite.cssWidth + 10,
              sprite.cssHeight + 10
            );
            ctx.globalCompositeOperation = "source-over";
            ctx.globalAlpha = clamp(stream.alpha * 1.45, 0, 0.9);
            ctx.drawImage(
              sprite,
              stream.x,
              y,
              sprite.cssWidth * 1.08,
              sprite.cssHeight * 1.08
            );
          }
          ctx.globalAlpha = clamp(stream.alpha * Math.pow(fade, 1.5) * flicker, 0, 1);
          ctx.drawImage(sprite, stream.x, y, sprite.cssWidth, sprite.cssHeight);
        }
      }
      ctx.globalAlpha = 1;
    }

    drawFrame(now) {
      if (!this.lastTime) this.lastTime = now;
      this.frameDelta = Math.min(50, now - this.lastTime);
      this.lastTime = now;
      this.elapsed += this.frameDelta;
      this.ctx.clearRect(0, 0, this.w, this.h);
      this.drawField();
      this.drawStreams();
    }

    drawStatic() {
      this.frameDelta = 0;
      this.elapsed = 0;
      this.ctx.clearRect(0, 0, this.w, this.h);
      this.drawField();
      this.drawStreams();
    }

    tick = (now) => {
      if (!this.running) return;
      this.drawFrame(now);
      this.raf = window.requestAnimationFrame(this.tick);
    };

    start() {
      if (this.running) return;
      if (this.paused || !this.visible || this.reduced) {
        if (!this.running && (this.paused || this.reduced)) this.drawStatic();
        return;
      }
      this.running = true;
      this.lastTime = 0;
      this.raf = window.requestAnimationFrame(this.tick);
    }

    stop() {
      this.running = false;
      window.cancelAnimationFrame(this.raf);
    }

    pause() {
      this.paused = true;
      this.stop();
    }

    resume() {
      if (this.reduced) this.reduced = false;
      this.paused = false;
      if (this.visible) this.start();
    }

    isPaused() {
      return this.paused;
    }

    destroy() {
      this.stop();
      document.removeEventListener("visibilitychange", this.onVisibility);
      if (this.ro) this.ro.disconnect();
      else window.removeEventListener("resize", this.onResize);
      this.streams = [];
      this.tile = null;
    }
  }

  const instances = new WeakMap();

  function init(root, options) {
    if (!root) return null;
    if (instances.has(root)) return instances.get(root);
    const instance = new DataFlowBackground(root, options);
    instances.set(root, instance);
    return instance;
  }

  const autoInit = () => {
    document.querySelectorAll("[data-dataflow]").forEach((root) => init(root));
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", autoInit, { once: true });
  } else {
    autoInit();
  }

  window.DataFlowBackground = {
    init,
    version: "1.0.0",
    prefersReducedMotion,
  };
})();
