(() => {
  const D = document,
    R = D.documentElement,
    $ = (s, r = D) => r.querySelector(s),
    $$ = (s, r = D) => [...r.querySelectorAll(s)],
    T = __T__,
    GEO = {
      d: {
        cx: 1164.2,
        cy: 482.9,
        r: 173.2,
        mw: 482.3,
        mx: 0.3,
        my: 1.8,
        rot: -4.204,
        rx: 933.8,
        ry: 225.5,
        rs: 462,
        lx: 1164.3,
        ly: 485.2,
        lr: 130,
      },
      p: {
        cx: 261.65,
        cy: 388.5,
        r: 75.5,
        mw: 118.15,
        mx: -2.03,
        my: 14.04,
        rot: -4.195,
        rx: 161.4,
        ry: 276.3,
        rs: 201.3,
        lx: 249.6,
        ly: 422.1,
        lr: 78.7,
      },
    },
    calm = R.classList.contains("calm"),
    fine = matchMedia("(hover:hover) and (pointer:fine)").matches,
    tall = matchMedia("(max-aspect-ratio:4/5)"),
    c01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v),
    map = (p, a, b) => c01((p - a) / (b - a)),
    lerp = (a, b, t) => a + (b - a) * t,
    ease = (t) => t * t * (3 - 2 * t),
    out = (t) => (t >= 1 ? 1 : 1 - 2 ** (-10 * t)),
    io = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (2 - 2 * t) ** 3 / 2),
    px = (v) => v.toFixed(2) + "px",
    css = (e, o) => {
      for (const k in o) {
        const v = o[k];
        if ((e._s || (e._s = {}))[k] !== v) {
          e._s[k] = v;
          k[0] === "-" ? e.style.setProperty(k, v) : (e.style[k] = v);
        }
      }
    },
    vis = (e, v) => css(e, { visibility: v ? "visible" : "hidden" });
  /* pictures wait until they are two screens away */
  const ext = () =>
      /avif$/.test($(".tin .t").currentSrc) ? ".avif" : ".webp",
    load = (e) => {
      for (const i of e.matches("[data-src],[data-srcset]")
        ? [e]
        : $$("[data-src],[data-srcset]", e)) {
        if (i.dataset.srcset) {
          i.srcset = i.dataset.srcset;
          delete i.dataset.srcset;
        }
        if (i.dataset.src) {
          i.src = i.dataset.src.replace(".x", ext());
          delete i.dataset.src;
        }
      }
    };
  const far = new IntersectionObserver(
    (es) =>
      es.forEach((e) => {
        if (e.isIntersecting) {
          far.unobserve(e.target);
          load(e.target);
        }
      }),
    { rootMargin: "220% 0px" },
  );
  /* the smallest height a phone browser shows: what must be read stays inside it */
  const SV = D.createElement("i");
  SV.style.cssText =
    "position:absolute;top:0;width:0;height:100svh;visibility:hidden";
  D.body.append(SV);
  const svh = () => SV.offsetHeight || innerHeight;
  /* the engine: the visitor's own scroll drives every scene, a little softened */
  const S = [],
    SK = [];
  let raf = 0,
    last = 0;
  const measure = () => {
    /* a stage that has sunk under the next one is measured at its full size */
    const k = SK.map((e) => e.style.transform);
    SK.forEach((e) => (e.style.transform = "none"));
    measure1();
    SK.forEach((e, i) => (e.style.transform = k[i]));
  };
  let laid = 0;
  const measure1 = () => {
    for (const s of S) {
      const r = s.el.getBoundingClientRect(),
        y = r.top + scrollY,
        h = innerHeight;
      if (s.pass) {
        s.top = y - h;
        s.len = Math.max(1, r.height + h);
      } else {
        s.top = y;
        s.len = Math.max(1, r.height - h * (1 + (s.cover || 0)));
      }
      s.size && s.size();
    }
    laid && laid();
  };
  const frame = (now) => {
    const dt = Math.max(4, Math.min(50, now - last));
    last = now;
    let live = 0;
    for (const s of S) {
      const t = c01((scrollY - s.top) / s.len),
        d = t - s.p;
      if (s.p < 0 || !s.lag || Math.abs(d) < 0.00015) s.p = t;
      else {
        s.p += d * (1 - Math.exp(-dt / s.lag));
        live = 1;
      }
      if (s.p !== s.q) {
        s.q = s.p;
        s.fn(s.p);
      }
    }
    raf = live ? requestAnimationFrame(frame) : 0;
  };
  const kick = () => {
      if (!raf) {
        last = performance.now();
        raf = requestAnimationFrame(frame);
      }
    },
    again = () => {
      measure();
      S.forEach((s) => (s.q = null));
      kick();
    };
  const scene = (el, fn, o = {}) => {
    S.push(Object.assign({ el, fn, p: -1, lag: fine ? 95 : 60 }, o));
  };
  /* text: cut into words, every line comes up from behind itself */
  const split = (el) => {
    const ch = el.dataset.r === "c";
    let k = 0;
    const walk = (n) => {
      for (const c of [...n.childNodes]) {
        if (c.nodeType === 3) {
          const f = D.createDocumentFragment();
          for (const p of ch
            ? [...c.textContent]
            : c.textContent.split(/(\s+)/)) {
            if (!p) continue;
            if (!p.trim()) {
              f.append(" ");
              continue;
            }
            const w = D.createElement("span"),
              i = D.createElement("i");
            w.className = p === "," ? "w cm" : "w";
            i.textContent = p;
            ch && i.style.setProperty("--c", k++);
            w.append(i);
            f.append(w);
          }
          c.replaceWith(f);
        } else if (
          c.nodeType === 1 &&
          !c.classList.contains("st") &&
          !c.classList.contains("vh")
        )
          walk(c);
      }
    };
    walk(el);
    /* the full stop never leaves its word */ $$(".st", el).forEach((s) => {
      const w = s.previousElementSibling;
      if (w && w.className === "w") {
        const b = D.createElement("span");
        b.style.whiteSpace = "nowrap";
        w.before(b);
        b.append(w, s);
      }
    });
    el.classList.add("rs");
  };
  const lines = (el) => {
    const ws = $$(".w,.st", el),
      t = ws.map((w) =>
        w.classList.contains("w") ? w.getBoundingClientRect().bottom : null,
      );
    let top = null,
      l = -1;
    ws.forEach((w, i) => {
      if (t[i] !== null && (top === null || Math.abs(t[i] - top) > 6)) {
        top = t[i];
        l++;
      }
      (w.classList.contains("w") ? w.firstChild : w).style.setProperty(
        "--l",
        Math.max(0, l),
      );
    });
  };
  const show = (e) => {
      if (e.dataset.r !== undefined && e.dataset.r !== "c") lines(e);
      e.classList.add("in");
    },
    see = new IntersectionObserver(
      (es) =>
        es.forEach((e) => {
          if (e.isIntersecting) {
            see.unobserve(e.target);
            show(e.target);
          }
        }),
      { rootMargin: "0px 0px -11% 0px" },
    );
  /* the fleece turns. One lap of it lies flat in a picture and is laid round the cylinder strip by strip, so it rolls and never jumps */
  const fleece = (cv) => {
    const X = cv.getContext("2d"),
      pic = (u) => {
        const i = new Image();
        i.src = "/assets/ny3/" + u + ext();
        return i.decode().then(() => i);
      };
    let T = 0,
      M,
      k = "",
      w = 0,
      h = 0,
      q = -1,
      a0 = 0;
    const draw = () => {
      if (!T || !w) return;
      const P = k === "p",
        tw = T.naturalWidth,
        th = T.naturalHeight,
        L = (P ? th : tw) / 1.05,
        S = P ? h : w,
        R = P ? 0.4306 : 0.4303,
        n = Math.ceil(S / 3),
        z = S / n,
        lap = (i) =>
          Math.asin(Math.max(-1, Math.min(1, ((i / n - 0.5) / R) * 0.985))) /
          6.28319;
      X.globalCompositeOperation = "source-over";
      X.clearRect(0, 0, w, h);
      for (let i = 0; i < n; i++) {
        const t = lap(i),
          o = Math.max(1, (lap(i + 1) - t) * L);
        let u = (t + a0) % 1;
        if (u < 0) u++;
        u *= L;
        P
          ? X.drawImage(T, 0, u, tw, o, 0, i * z, w, z + 0.6)
          : X.drawImage(T, u, 0, o, th, i * z, 0, z + 0.6, h);
      }
      X.globalCompositeOperation = "multiply";
      X.drawImage(M, 0, 0, w, h);
      X.globalCompositeOperation = "destination-in";
      X.drawImage(M, 0, 0, w, h);
    };
    return {
      load(v) {
        if (k === v) return;
        k = v;
        T = 0;
        Promise.all([pic("fleece-" + v), pic("nap-" + v)])
          .then((r) => {
            T = r[0];
            M = r[1];
            q = -1;
            draw();
          })
          .catch(() => {});
      },
      size(W, H) {
        const d = Math.min(devicePixelRatio || 1, 2.5),
          a = Math.round(W * d),
          b = Math.round(H * d);
        if (a !== w || b !== h) {
          w = cv.width = a;
          h = cv.height = b;
          draw();
        }
      },
      /* how far it has gone, in the length of its own fleece */ go(x) {
        const n = Math.round(x * 1500);
        if (n === q) return;
        q = n;
        a0 = -x * 1.482;
        draw();
      },
    };
  };
  /* the pieces of the roller, in the length of the fleece: its picture and the fleece itself, seen from the middle of the axle */
  const RL = {
      m: [-1.5686, -0.6854, 2.1559, 1.4492],
      w: [-1.4637, -0.7265, 2.0664, 1.5874],
      p: [-0.72, -0.375, 1.66, 2.05],
      nd: [-0.1314, -0.5212, 0.2627, 1.0424],
      np: [-0.5208, -0.13125, 1.0417, 0.2625],
    },
    roller = (el, big) => {
      const rb = $(".rb", el),
        cv = $(".nap", el),
        f = fleece(cv);
      let L = 1,
        P = 0,
        v = "";
      return {
        f,
        size(l, p) {
          L = l;
          P = p;
          const put = (e, q) => {
              e.style.left = px(q[0] * L);
              e.style.top = px(q[1] * L);
              e.style.width = px(q[2] * L);
              e.style.height = px(q[3] * L);
            },
            n = P ? RL.np : RL.nd,
            k = P ? "p" : big;
          put(rb, RL[k]);
          put(cv, n);
          f.size(n[2] * L, n[3] * L);
          if (k !== v) {
            v = k;
            rb.dataset.src = "/assets/ny3/roll-" + k + ".x";
            if (el.near) {
              load(el);
              f.load(P ? "p" : "d");
            }
          }
        },
        near() {
          el.near = 1;
          load(el);
          f.load(P ? "p" : "d");
        },
        at(x, y, d) {
          css(el, { transform: `translate3d(${px(x)},${px(y)},0)` });
          f.go(d / L);
        },
      };
    };
  /* 1. into the paint. It is only paint, and it carries one line. Then the table comes up: a tired page on paper, and the roller that covers it. The last coat is yours to pull */
  const OB = {
    d: {
      w: 610,
      h: 431,
      c: [-79, -60, 806.4, 552],
      a: [-79, -60, 787.2, 576],
      n: 472,
    },
    p: {
      w: 262,
      h: 367,
      c: [-27.4, -57.6, 316.8, 470.4],
      a: [-27.4, -24, 321.6, 427.2],
      n: 296,
    },
  };
  const dive = (pin, o = {}) => {
    /* the first screen is cut in two along its middle. Each half lies on its own plate, and the plates part */
    const cam = $(".cam", pin),
      halves = !calm && !o.still;
    let h1 = 0,
      h2 = 0,
      i1 = 0,
      i2 = 0;
    if (halves) {
      const mk = (c) => {
          const e = D.createElement("div");
          e.className = c;
          return e;
        },
        c2 = cam.cloneNode(true);
      h1 = mk("hf hf1");
      h2 = mk("hf hf2");
      i1 = mk("hi");
      i2 = mk("hi");
      cam.before(h1, h2);
      h1.append(i1);
      i1.append(cam);
      $(".wetp", c2)?.remove();
      const t1 = $(".tin .t", cam);
      $(".tin .t", c2).removeAttribute("onload");
      cam.classList.contains("in") ||
        ["load", "error"].forEach((k) =>
          t1.addEventListener(k, () => [cam, c2].forEach((e) => e.classList.add("in"))),
        );
      setTimeout(() => [cam, c2].forEach((e) => e.classList.add("in")), 3200);
      c2.setAttribute("aria-hidden", "true");
      $$("img", c2).forEach((i) => (i.alt = ""));
      h2.append(i2);
      i2.append(c2);
      /* the copy comes in step with the first: whatever is still settling on one half is at the same place on the other */
      requestAnimationFrame(() =>
        [".tin .t", ".tin .sh", "h1"].forEach((q) => {
          const x = $(q, cam).getAnimations?.() || [],
            y = $(q, c2).getAnimations?.() || [];
          x.forEach((n, i) => y[i] && (y[i].currentTime = n.currentTime));
        }),
      );
    }
    const tin = $(".tin", pin),
      base = $(".base", pin),
      hole = $(".hole", pin),
      po = $(".po img", pin),
      cta = hole && $(".cta", hole),
      cw = cta && $(".cw", cta),
      ch = cta && $(".ch", cta),
      cz = cta ? [$(".lb", cta), ch, $(".ask", cta), $(".cs", cta)] : [],
      tbl = $(".tbl", pin),
      ink = $(".ink", pin),
      pap = $(".pap", pin),
      cot = $(".cot", pin),
      ci = $("img", cot),
      cmp = $(".cmp", pin),
      rl = $(".rlr", pin),
      dg = $(".drg", pin),
      ex = $(".ex", pin),
      s1 = $$(".say1", pin),
      s2 = $$(".say2", pin),
      ro = roller(rl, "m");
    let W,
      H,
      cut = 0,
      mid = 0,
      T,
      b,
      c = 1,
      X0 = 0,
      Y0 = 0;
    let sv = 9,
      au = 9,
      su = null,
      id = 0,
      ok = 0,
      side = 0;
    const fit = (e, w) => {
        e.style.fontSize = "100px";
        return (100 * w) / e.firstChild.offsetWidth;
      },
      all = (l, t) =>
        l.forEach((e) => {
          e.style.cssText = t;
          e._s = null;
        });
    const sn = halves ? $$(".dive>.sn") : [];
    const size = function () {
      W = pin.clientWidth;
      H = pin.clientHeight;
      T = tall.matches;
      b = T ? OB.p : OB.d;
      /* under a finger the page has two places to stop here: shut, and open on the offer. A flick does not fly past the offer */
      if (sn.length && !fine && this && this.len) {
        css(sn[0], { top: "0px", scrollSnapStop: "normal" });
        css(sn[1], { top: px(fn.rest * this.len) });
      }
      const vh = Math.min(H, svh());
      /* the cut runs straight through the paint: what opens is what is in the tin. The offer ends up in the middle of what a phone shows before its bars go away */
      cut = Math.round(tin.offsetTop);
      mid = Math.round(vh * 0.5);
      css(pin, { "--cut": px(cut), "--mid": px(mid) });
      const gut =
          base.firstElementChild.getBoundingClientRect().left -
          pin.getBoundingClientRect().left,
        G = W - 2 * gut;
      /* the line of the offer takes the width of the page, as far as the height lets it */
      if (ch) {
        ch._s = null;
        ch.style.fontWeight = 800;
        ch.style.fontSize = "100px";
        ch.style.fontSize = px(
          Math.min((100 * G * 0.99) / cw.offsetWidth, vh * (T ? 0.155 : 0.27)),
        );
      }
      let f1, f2;
      if (T) {
        const top = Math.max(20, vh * 0.035);
        s2[0].style.cssText = "font-weight:800;letter-spacing:-.046em";
        f2 = Math.min(fit(s2[0], G * 0.985), vh * 0.15);
        f1 = Math.min(fit(s1[0], G * 0.62), f2 * 0.62);
        all(
          s1,
          `font-size:${px(f1)};left:${px(gut - f1 * 0.03)};top:${px(top)}`,
        );
        all(
          s2,
          `font-size:${px(f2)};left:${px(gut - f2 * 0.04)};top:${px(top + f1 * 1.04)}`,
        );
        const y = top + f1 * 1.04 + f2 * 0.8;
        ex.style.cssText = `right:${px(gut)};top:${px(top + f1 * 0.18)};width:8.5em;font-size:.8125rem;line-height:1.22;text-align:right`;
        c = Math.min(G / 298, (vh - y - 14 - vh * 0.035) / (b.h + 46), 1.6);
        X0 = (W - b.w * c) / 2;
        Y0 =
          y +
          14 +
          46 * c +
          Math.max(0, (vh - y - 14 - vh * 0.035 - (b.h + 46) * c) * 0.4);
      } else if (W / vh < 1.42) {
        const bot = vh - Math.max(26, vh * 0.045);
        s2[0].style.cssText = "font-weight:800;letter-spacing:-.046em";
        f2 = Math.min(fit(s2[0], G * 1.0), vh * 0.27);
        f1 = f2 * 0.36;
        all(
          s2,
          `font-size:${px(f2)};left:${px(gut - f2 * 0.06)};top:${px(bot - f2 * 0.813)}`,
        );
        all(
          s1,
          `font-size:${px(f1)};left:${px(gut - f1 * 0.04)};top:${px(bot - f2 * 0.8 - f1 * 1.13)}`,
        );
        const t = Math.max(40, vh * 0.045),
          fb = bot - f2 * 0.8 - f1 * 1.13 - vh * 0.035;
        c = Math.min((fb - t) / 540, G / 1183, 1.9);
        X0 = gut + (G - 1183 * c) / 2 + 509 * c;
        Y0 = t + (fb - t - 540 * c) / 2 + (248 - b.h / 2) * c;
        ex.style.cssText = `right:${px(gut)};top:${px(bot - f2 * 0.8 - f1 * 0.72)}`;
      } else {
        const gap = parseFloat(getComputedStyle(base).columnGap),
          q = (G - 11 * gap) / 12,
          wl = 5 * q + 4 * gap,
          wr = 7 * q + 6 * gap,
          bot = vh - Math.max(30, vh * 0.055);
        f1 = fit(s1[0], wl * 0.97);
        s2[0].style.cssText = "font-weight:800;letter-spacing:-.046em";
        f2 = Math.min(fit(s2[0], wr * 0.985), vh * 0.2);
        f1 = Math.min(f1, f2 * 0.56);
        all(
          s1,
          `font-size:${px(f1)};left:${px(gut - f1 * 0.04)};top:${px(bot - f1 * 0.883)}`,
        );
        all(
          s2,
          `font-size:${px(f2)};left:${px(gut + wl + gap - f2 * 0.07)};top:${px(bot - f2 * 0.813)}`,
        );
        const t = Math.max(24, vh * 0.045),
          fb = bot - f2 * 0.775 - vh * 0.03;
        c = Math.min((fb - t) / 540, G / 1183, 1.9);
        X0 = gut + (G - 1183 * c) / 2 + 509 * c;
        Y0 = t + (fb - t - 540 * c) / 2 + (248 - b.h / 2) * c;
        ex.style.cssText = `left:${px(gut)};top:${px(bot - f1 * 0.883 - f1 * 0.34)}`;
      }
      const put = (e, q) => {
        e.style.left = px(X0 + q[0] * c);
        e.style.top = px(Y0 + q[1] * c);
        e.style.width = px(q[2] * c);
        e.style.height = px(q[3] * c);
      };
      put(pap, b.a);
      put(cot, b.c);
      put(cmp, [-40, -20, b.w + 100, b.h + 40]);
      const v = T ? "-p." : "-d.";
      pap._s = null;
      [pap, ci].forEach((i) => {
        const k = i.dataset.src || i.getAttribute("src");
        if (k) {
          const n = k.replace(/-[dp]\./, v);
          if (n !== k) i.dataset.src ? (i.dataset.src = n) : (i.src = n);
        }
      });
      cot._s = null;
      ro.size(b.n * c, T);
      dg.style.cssText = T ? "" : `left:${px(-556 * c)};top:${px(-96 * c)}`;
      css(cmp, { pointerEvents: T ? "none" : "auto" });
    };
    const draw = () => {
      const s = c01(sv),
        g = calm ? 800 : Math.round(lerp(800, 200, map(s, 0.12, 1)) / 4) * 4;
      s2.forEach((e) =>
        css(e, { fontWeight: g }),
      );
      if (T) {
        const y = Y0 + b.h * c * (1 - sv);
        css(cot, {
          clipPath:
            side > 1
              ? "inset(0 0 100% 0)"
              : `inset(0 0 ${px(Math.max(0, Y0 + (b.c[1] + b.c[3]) * c - y))} 0)`,
        });
        ro.at(X0 + (b.w * c) / 2 + side, y, y);
      } else {
        const x = X0 + b.w * c * sv;
        css(cot, {
          clipPath: `inset(0 0 0 ${px(Math.max(0, x - X0 - b.c[0] * c))})`,
        });
        ro.at(x, Y0 + (b.h * c) / 2, x);
      }
      const n = Math.round(100 - 100 * s);
      if (n !== cmp._n) {
        cmp._n = n;
        cmp.setAttribute("aria-valuenow", n);
      }
    };
    const tick = () => {
        const t = su === null ? au : su,
          d = t - sv;
        sv += d * 0.16;
        if (Math.abs(d) < 0.0005) {
          sv = t;
          id = 0;
        }
        draw();
        if (id) id = requestAnimationFrame(tick);
      },
      wake = () => {
        id || (id = requestAnimationFrame(tick));
      },
      used = () => {
        rl.used = 1;
        rl.classList.remove("ask");
        wake();
      },
      at = (e) => {
        su = Math.max(
          -0.04,
          Math.min(
            1.12,
            (e.clientX - pin.getBoundingClientRect().left - X0) / (b.w * c),
          ),
        );
        used();
      };
    cmp.addEventListener("pointermove", (e) => {
      if (
        !ok ||
        (e.pointerType === "mouse" ? !(e.movementX || e.movementY) : !e.buttons)
      )
        return;
      at(e);
    });
    cmp.addEventListener("pointerdown", (e) => {
      if (!ok) return;
      e.pointerType !== "mouse" && cmp.setPointerCapture(e.pointerId);
      at(e);
    });
    cmp.addEventListener("pointerleave", (e) => {
      if (e.pointerType === "mouse") {
        su = null;
        wake();
      }
    });
    cmp.addEventListener("keydown", (e) => {
      const d = {
        ArrowLeft: -0.06,
        ArrowDown: -0.06,
        ArrowRight: 0.06,
        ArrowUp: 0.06,
      }[e.key];
      if (!d) return;
      e.preventDefault();
      su = c01((su === null ? au : su) + d);
      used();
    });
    /* K screens of scroll. 0 to 1: the plates part. Then the offer stands still, the table comes up over it, and the roller does its work */
    const K = 4.45,
      PAR = 0.1,
      fn = (p) => {
        const S_ = p * K,
          sp = ease(map(S_, 0.03, 1)),
          open = sp > 0,
          a = sp * cut,
          z = sp * (H - cut),
          up = ease(map(S_, 1.57, 2.25));
        if (h1) {
          css(h1, { transform: open ? `translate3d(0,${px(-a)},0)` : "none" });
          css(h2, { transform: open ? `translate3d(0,${px(z)},0)` : "none" });
          /* what lies on a plate moves a little slower than its edge: the cut has depth */
          css(i1, {
            transform: open ? `translate3d(0,${px(a * PAR)},0)` : "none",
          });
          css(i2, {
            transform: open ? `translate3d(0,${px(-z * PAR)},0)` : "none",
          });
          if (open !== !!h1.on) {
            h1.on = open;
            h1.classList.toggle("on", open);
            h2.classList.toggle("on", open);
          }
          vis(h1, sp < 1);
          vis(h2, sp < 1);
        }
        o.on && o.on(!open);
        css(base, { transform: open ? `translate3d(0,${px(z)},0)` : "none" });
        vis(base, sp < 1);
        hole && vis(hole, open && up < 1);
        vis(tbl, up > 0);
        if (hole && open && up < 1) {
          css(po, {
            transform: `scale(${(1.2 - 0.2 * ease(map(S_, 0.03, 1.9))).toFixed(4)})`,
          });
          /* the line is there from the first pixel and is read through the gap. The rest comes when there is room for it */
          cz.forEach((e, i) => {
            const t = i === 1 ? 1 : out(map(S_, 0.4 + i * 0.06, 0.95 + i * 0.05));
            i === 1 ||
              css(e, {
                opacity: t.toFixed(3),
                transform: t < 1 ? `translate3d(0,${px((1 - t) * 30)},0)` : "none",
              });
          });
          const k = (cut - mid) * (1 - sp) - up * H * 0.07;
          css(cta, {
            transform: k ? `translate3d(0,${px(k)},0)` : "none",
            opacity: (1 - up * 0.55).toFixed(3),
          });
          const w = Math.round(lerp(200, 800, ease(map(sp, 0.12, 0.96))) / 4) * 4;
          css(ch, {
            fontWeight: w,
            filter: up > 0.02 ? `blur(${(up * 9).toFixed(1)}px)` : "none",
          });
        }
        if (up <= 0) {
          ok = 0;
          return;
        }
        const d = (1 - up) * H,
          k = px(Math.min(44, W * 0.028 + 8, d * 0.5));
        css(tbl, {
          transform: `translate3d(0,${px(d)},0)`,
          borderRadius: `${k} ${k} 0 0`,
        });
        css(ink, { transform: `translate3d(0,${px(-d)},0)` });
        /* wide: the print-out is laid on the table from the side, so it never crosses the line */ if (
          !T
        ) {
          const e = 1 - out(map(S_, 1.81, 2.55));
          css(pap, {
            transform: e
              ? `translate3d(${px((W - X0 + 90 * c) * e)},${px(-H * 0.1 * e - d)},0) rotate(${(7 * e).toFixed(2)}deg)`
              : "none",
          });
        } else css(pap, { transform: "none" });
        css(ex, { opacity: map(S_, 2.25, 2.45).toFixed(2) });
        if (T) {
          side = (1 - out(map(S_, 1.97, 2.45))) * W * 1.25;
          au = lerp(1.055, 0.1, ease(map(S_, 2.41, 3.95)));
        } else
          au = lerp(
            (W + 590 * c - X0) / (b.w * c),
            0.03,
            ease(map(S_, 1.95, 4.0)),
          );
        ok = !T && S_ > 3.45;
        rl.classList.toggle("ask", ok && !rl.used);
        cmp.style.cursor = ok && fine ? "none" : "";
        if (o.still) {
          au = T ? 0.45 : 0.52;
          side = 0;
        }
        if (!ok) su = null;
        if (su === null && !id) {
          sv = au;
          draw();
        } else wake();
      };
    /* where the screen is fully open, and where the offer stands still, as parts of the whole scene */
    fn.open = 1 / K;
    fn.rest = 1.2 / K;
    return { size, fn, ro };
  };
  /* 2. steel letters on the same cloth. The roller gives every line its coat */
  const wall = (el) => {
    const st = $(".wst", el),
      img = $(".wp img", st),
      wo = $(".wo", st),
      L = $$(".lane", st),
      who = $(".who", st),
      ro = roller($(".rol", st), "w"),
      Y = __WY__;
    let W, H, u, P, n, B, T0;
    const size = () => {
      W = st.clientWidth;
      H = st.clientHeight;
      P = tall.matches;
      u = img.offsetWidth / (P ? 480 : 1920);
      n = P ? 1 : 4;
      T0 = wo.offsetTop;
      B = wo.offsetLeft + (P ? 210 * u : 0);
      const lx = wo.offsetLeft;
      ro.size((P ? 480 : 223) * u, P);
      L.forEach((l, i) => {
        const o = $(".wo", l);
        l.style.display = i < n ? "" : "none";
        if (P) {
          l.style.cssText = "top:0;height:100%";
          o.style.left = px(lx);
          o.style.top = px(T0);
        } else {
          l.style.top = px(T0 + Y[i] * u);
          l.style.height = px(
            (Y[i + 1] - Y[i] + (i < n - 1 ? 5 : 0)) * u + 0.5,
          );
          o.style.left = px(lx);
          o.style.top = px(-Y[i] * u);
        }
        l._s = l.firstElementChild._s = null;
      });
    };
    const fn = (p) => {
      const q = map(p, P ? 0.075 : 0.005, 0.97) * n;
      let on = 0;
      for (let i = 0; i < n; i++) {
        const f = c01(q - i),
          l = L[i],
          c = l.firstElementChild;
        vis(l, f > 0);
        if (P) {
          const y = lerp(42 * u, H + 100 * u, f);
          css(l, {
            transform:
              f < 1 ? `translate3d(0,${px(Math.min(0, y - H))},0)` : "none",
          });
          css(c, {
            transform:
              f < 1 ? `translate3d(0,${px(Math.max(0, H - y))},0)` : "none",
          });
          if (f < 1) {
            on = 1;
            ro.at(B + (1 - ease(map(p, 0, 0.08))) * W * 1.25, y, y);
          }
        } else {
          const x = lerp(-112 * u, W + 335 * u, f);
          css(l, {
            transform:
              f < 1 ? `translate3d(${px(Math.min(0, x - W))},0,0)` : "none",
          });
          css(c, {
            transform:
              f < 1 ? `translate3d(${px(Math.max(0, W - x))},0,0)` : "none",
          });
          if (!on && f < 1) {
            on = 1;
            ro.at(x, T0 + (i + 0.5) * 200 * u, x);
          }
        }
      }
      vis($(".rol", st), on);
      who.classList.toggle("on", q > n - 0.03);
    };
    new IntersectionObserver(
      (e, o) => {
        if (e[0].isIntersecting) {
          o.disconnect();
          ro.near();
        }
      },
      { rootMargin: "200% 0px" },
    ).observe(el);
    return { size, fn };
  };
  /* screens of scroll from one of the three words to the next */
  const STEP = 0.98;
  /* 3. the work. First one line of type: every letter of it changes into the typeface of another site as the sheet comes up. Then the sites go by sideways, each in its own place and its own typeface, behind one phone that shows the site it stands on. The line and every site are stops */
  const reel = (el) => {
    const pin = $(".spin", el),
      trk = $(".trk", pin),
      p0 = $(".p0", trk),
      lv = $(".lv", p0),
      LT = $$(".lc", lv),
      LW = $$(".lw", lv),
      P = $$(".wk", trk),
      n = P.length,
      ph = $(".ph", pin),
      scr = $(".scr", ph),
      fs = $(".fs", scr),
      /* two of the sites have no phone: their own first screen fills this one, and plays when it has landed */
      FL = P.map((e) => e.classList.contains("fl_")),
      F = $$(".fr", fs).map((e, i) => ({ e, v: $("video", FL[i] ? P[i] : e), full: FL[i] && P[i], rn: $(".rdg b", P[i]) })),
      bars = P.map((e) => $(".bars", e)),
      N = P.map((e) => $(".nm", e)),
      /* every place lies there in two states. The upper one, with its coat on, is uncovered from the left */
      W1 = P.map((e) => $(".w1", e)),
      K1 = P.map((e) => +e.dataset.k),
      LE = P.map((e) => e.classList.contains("pl_")),
      nx = $(".how"),
      /* screens of scroll: the line rests for P0, a site rests for PD, and it takes TD to get to the next. After the last one the stage stays for TAIL, while the next section comes up over it */
      P0 = 0.42,
      PD = 0.34,
      TD = 0.86,
      TAIL = 0.62,
      LL = P0 + n * (TD + PD) + TAIL;
    let W = 1,
      H = 1,
      x0 = 0,
      sw = 1,
      top = 0,
      st = [],
      cur = -1,
      gut = 0,
      xx = 0,
      mv = 0,
      on = 0;
    el.style.setProperty("--len", LL.toFixed(3));
    /* the handset and the first picture of every film are unpacked as soon as they are here, so the phone never stands without its body or with an empty screen */
    [$(".hs", ph), ...F.map((f) => $("img", f.e))].forEach((i) =>
      i?.addEventListener("load", () => i.decode?.().catch(() => {}), {
        once: true,
      }),
    );
    /* the smaller film is only asked for where the device plays it without effort. Everywhere else the film every device plays in its hardware */
    let av1 = 0;
    navigator.mediaCapabilities
      ?.decodingInfo({
        type: "file",
        video: {
          contentType: 'video/mp4;codecs="av01.0.08M.08"',
          width: 786,
          height: 1690,
          bitrate: 7e5,
          framerate: 30,
        },
      })
      .then(
        (r) => (av1 = r.supported && r.smooth && r.powerEfficient),
        () => {},
      );
    const size = function () {
      W = pin.clientWidth;
      H = pin.clientHeight;
      top = this.top;
      const T = tall.matches,
        vh = Math.min(H, svh());
      gut = parseFloat(getComputedStyle(P[0].querySelector(".pt")).paddingLeft) || 0;
      ph.style.top = "";
      ph.style.transform = "none";
      /* the line takes the width of the page in both of its states: as it is written, and with a typeface to every letter */
      lv.style.fontSize = "100px";
      const w = LT.map((e) => [...e.children].map((i, k) => i.offsetWidth - (k ? 2.5 : 7))),
        sp = 24,
        dot = 34;
      LT.forEach((e, i) => {
        e.style.setProperty("--a", (w[i][0] / 100).toFixed(4) + "em");
        e.style.setProperty("--b", (w[i][1] / 100).toFixed(4) + "em");
      });
      const sum = [0, 1].map((k) => {
        let i = 0;
        const l = LW.map((e) =>
          [...e.children].reduce((a) => a + w[i++][k], 0),
        );
        l[l.length - 1] += dot;
        return T ? Math.max(...l) : l.reduce((a, b) => a + b, sp * (l.length - 1));
      });
      lv.style.fontSize = px(
        Math.min((100 * (W - 2 * gut) * 0.985) / Math.max(...sum), vh * (T ? 0.2 : 0.46)),
      );
      /* all the names get the same measure, so the edges stand still while everything else changes. Upright the phone stands right below the longest text */
      const r1 = scr.getBoundingClientRect().left - pin.getBoundingClientRect().left,
        M = T ? W - 2 * gut : r1 - gut - W * 0.035;
      /* wide: where the phone stands on the left, the words stand on the right, with the same measure */
      mv = T ? 0 : W - 2 * r1 - scr.offsetWidth;
      css(pin, { "--tl": T ? "" : px(W - gut - M) });
      N.forEach((e, i) => {
        e.style.fontSize = "100px";
        const q = e.firstElementChild;
        /* wide: where no phone stands, a name may take the whole page */
        e.style.fontSize = px(
          Math.min((100 * (FL[i] && !T ? W - 2 * gut : M) * (T ? 1 : +e.dataset.m || 1)) / q.offsetWidth, (vh * (T ? 0.19 : 0.43)) / (q.offsetHeight / 100)),
        );
      });
      /* the running number keeps the room of its widest value, so nothing beside it moves */
      F.forEach((f) => {
        if (!f.full) return;
        const g = f.rn.cloneNode();
        g.style.cssText += ";white-space:pre;position:absolute;visibility:hidden;min-width:0";
        g.textContent = f.rn.dataset.n.replace(/[^|]*:/g, "").split("|").join("\n");
        f.rn.after(g);
        f.rn.style.minWidth = px(g.offsetWidth);
        g.remove();
      });
      if (T) {
        /* upright, a busy picture starts under the words and not behind them */
        const b = P.map((e) => $(".opn", e).getBoundingClientRect().bottom - e.getBoundingClientRect().top);
        P.forEach((e, i) => e.style.setProperty("--yb", px(b[i] + 10)));
        ph.style.top = px(Math.max(...b.map((v, i) => (FL[i] ? 0 : v + 14)), vh * 0.44));
      }
      const r2 = scr.getBoundingClientRect();
      x0 = r2.left - pin.getBoundingClientRect().left;
      sw = r2.width;
      const at_ = (s) => top + (s / LL) * this.len;
      st = [at_(P0 * 0.3), ...P.map((_, i) => at_(P0 + i * (TD + PD) + TD + PD / 2))];
      pin._s = trk._s = fs._s = ph._s = p0._s = lv._s = null;
      P.forEach((e, i) => (e._s = W1[i]._s = N[i]._s = null));
    };
    /* the stops: the line, every site, and the three words that follow. Upright the questions are one more */
    const rail = () => {
      const top_ = (e) => Math.round(e.getBoundingClientRect().top + scrollY),
        h = top_(nx),
        k = $("#know"),
        L = [...st.map((y, i) => [y, i ? st[2] - st[1] : H]), [h, h - st[n]]],
        add = (y) => L.push([y, y - L[L.length - 1][0]]);
      if (tall.matches) {
        $$("h3", nx).slice(1).forEach((e) => add(top_(e) - 66));
        add(top_(k));
      } else {
        /* wide: the questions and the price too. Questions that do not fit on one screen get a stop at their end */
        const y = top_(k),
          z = top_($("#price"));
        [h + H * STEP, h + 2 * H * STEP, y].forEach(add);
        z - y > H * 1.12 && add(z - H);
        add(z);
      }
      RAIL.set(L, 0, 0);
    };
    /* where the row stands after s screens: it rests on the line, and then on every site, and eases over in between */
    const at = (s) => {
      if (s <= P0) return 0;
      const u = TD + PD,
        i = Math.floor((s - P0) / u),
        f = s - P0 - i * u;
      return Math.min(n, i + (f < TD ? ease(f / TD) : 1));
    };
    /* every site is shown as a short film of the real page. It plays while its panel is the one on screen, and its first picture stays if a film cannot play */
    const film = (f) => {
        if (f.l || calm || navigator.connection?.saveData) return;
        f.l = 1;
        const v = f.v,
          u = v.dataset.v + (f.full ? (tall.matches ? "-p" : "-d") : "");
        v.muted = true;
        v.innerHTML =
          (av1
            ? `<source src="${u}.av1.mp4" type='video/mp4;codecs="av01.0.08M.08"'>`
            : "") + `<source src="${u}.mp4" type="video/mp4">`;
        v.lastElementChild.addEventListener("error", () => f.full && f.on && end_(f));
        v.load();
        v.addEventListener("playing", () => v.classList.add("on"));
        /* at its end the film gives way to its first picture, and starts again from there */
        v.addEventListener("ended", () => {
          if (f.full) return end_(f);
          v.classList.remove("on");
          clearTimeout(f.t);
          f.t = setTimeout(() => {
            v.currentTime = 0;
            f.on && v.play()?.catch(() => {});
          }, 700);
        });
      },
      /* a scene plays once. Its last picture stays, and the large picture of the same moment is laid over it. Where no film may play, that picture is all there is */
      end_ = (f) => {
        f.full.classList.add("dun");
        num(f, 1e9);
      },
      /* the number that runs along with a scene */
      num = (f, t) => {
        const l = f.nu || (f.nu = f.rn.dataset.n.split("|").map((q) => q.split(":")));
        let k = 0;
        while (l[k + 1] && +l[k + 1][0] <= t) k++;
        if (f.nk !== k) f.rn.textContent = l[(f.nk = k)][1];
      },
      runs = (f) => {
        if (!f.on || f.full.classList.contains("dun")) return;
        num(f, f.v.currentTime);
        requestAnimationFrame(() => runs(f));
      },
      play = (f) => {
        film(f);
        if (!f.l && !f.full) return;
        f.on = 1;
        clearTimeout(f.t);
        f.t = setTimeout(() => {
          if (!f.l) return end_(f);
          f.v.play()?.catch((e) => f.full && f.on && e.name !== "AbortError" && end_(f));
          f.full && runs(f);
        }, 260);
      },
      halt = (f) => {
        if (!f.on) return;
        f.on = 0;
        clearTimeout(f.t);
        f.l && f.v.pause();
        f.t = setTimeout(() => {
          f.v.classList.remove("on");
          if (f.l) f.v.currentTime = 0;
          if (f.full) {
            f.full.classList.remove("dun");
            num(f, 0);
          }
        }, 500);
      };
    const fn = (p) => {
      const x = (xx = at(p * LL)),
        w = Math.max(0, x - 1),
        i = Math.min(n - 2, Math.floor(w)),
        f = w - i,
        /* from one side to the other, where the next site wants it there. For a site without a phone it leaves with the site before, and comes back with the one after */
        a0 = LE[i] ? mv : 0,
        a1 = LE[i + 1] ? mv : 0,
        m = FL[i + 1] ? a0 - f * W : FL[i] ? a1 + (1 - f) * W : lerp(a0, a1, f),
        /* the join between two sites follows the edge between their panels for as long as that edge is behind the glass */
        J = Math.max(x0 + m, Math.min(x0 + m + sw, (1 - f) * W));
      css(trk, { transform: `translate3d(${px(-x * W)},0,0)` });
      /* the phone comes in with the first site */
      css(ph, { transform: x < 1 || m ? `translate3d(${px(Math.max(0, 1 - x) * W + m)},0,0)` : "none" });
      vis(ph, x > 0 && Math.abs(m) < W - 1);
      css(fs, {
        transform: `translate3d(${px(J - x0 - m - (i + 1) * sw)},0,0)`,
      });
      css(pin, { "--x": w.toFixed(4) });
      /* the line goes soft as it leaves, and no two of its letters leave at the same pace */
      const o0 = Math.min(1, x);
      css(p0, { "--o": o0.toFixed(4), opacity: x < 1 ? "" : "0" });
      css(lv, { filter: o0 > 0.03 ? `blur(${(o0 * (fine ? 12 : 7)).toFixed(1)}px)` : "none" });
      P.forEach((e, j) => {
        /* a panel that is out of sight stays in the page as it is, so its link can still be reached with the keyboard */
        const o = Math.max(-1, Math.min(1, j + 1 - x));
        /* it is only not drawn, so no sliver of it shows along the edge of the stage */
        css(e, {
          "--o": o.toFixed(4),
          opacity: o > -1 && o < 1 ? "" : "0",
        });
        /* the name comes into focus as it lands, and goes soft as it leaves */
        css(N[j], { filter: Math.abs(o) < 0.03 || o <= -1 || o >= 1 ? "none" : `blur(${(Math.abs(o) * (fine ? 9 : 5)).toFixed(1)}px)` });
        /* the coat goes on while the place lands, and where it stops half-way it goes on as the place leaves */
        const s0 = P0 + j * (TD + PD) + TD,
          s = p * LL,
          k = lerp(0, K1[j], ease(map(s, s0 - TD * 0.46, s0 + PD * 0.46))) + (1 - K1[j]) * ease(map(s, s0 + PD * 0.6, s0 + PD + TD * 0.5));
        css(W1[j], { "--k": k.toFixed(4) });
        /* the bars lie in every panel and are held still on the screen, so each panel draws them in its own colour */
        css(bars[j], { transform: `translate3d(${px(-o * W)},0,0)` });
      });
      F.forEach((q, j) => vis(q.e, Math.abs(j - w) < 1.02));
      films();
    };
    /* the film of the panel that has (all but) landed plays, and only while the stage is in sight: nothing of a film is fetched before that. The one before it runs on until it is mostly gone */
    const films = () => {
      const k = Math.round(xx) - 1,
        want = on && k >= 0 && Math.abs(xx - 1 - k) < 0.22 ? k : -1;
      if (want !== cur && (want >= 0 || !on || Math.abs(xx - 1 - cur) > 0.5)) {
        cur = want;
        F.forEach((q, j) => (j === cur ? play(q) : halt(q)));
        if (cur >= 0) ph.href = $("a.opn", P[cur]).href;
      }
    };
    /* as the sheet comes up, letter after letter takes the typeface of its own site */
    const near = () => {
      const t = el.getBoundingClientRect().top,
        a = 1 - t / H;
      LT.forEach((e, i) => {
        const v = a > 0.5 + (i * 0.5) / LT.length;
        v !== !!e.v && e.classList.toggle("on", (e.v = v));
      });
      on = a > 0 && t >= -H * (LL + 1.05) ? 1 : 0;
      films();
    };
    /* the phone is the thing on top: it moves a little with the mouse */
    if (fine && !calm) {
      let mx = 0,
        my = 0,
        cx = 0,
        cy = 0,
        id = 0;
      const t = () => {
        cx += (mx - cx) * 0.07;
        cy += (my - cy) * 0.07;
        ph.style.translate = `${px(cx * 9)} ${px(cy * 7)}`;
        id =
          Math.abs(mx - cx) + Math.abs(my - cy) > 0.002
            ? requestAnimationFrame(t)
            : 0;
      };
      pin.addEventListener(
        "pointermove",
        (e) => {
          mx = (e.clientX / innerWidth) * 2 - 1;
          my = (e.clientY / innerHeight) * 2 - 1;
          id || (id = requestAnimationFrame(t));
        },
        { passive: true },
      );
    }
    calm ||
      P.forEach((e, i) =>
        e.addEventListener("focusin", (ev) => {
          if (!ev.target.matches(":focus-visible")) return;
          const y = st[i + 1];
          Math.abs(y - scrollY) > innerHeight * 1.6 ? travel(y) : RAIL.go(y);
        }),
      );
    return { size, fn, near, rail, top: () => top };
  };
  /* 4. three words. Wide: one stage. The word you have come to stands as large as the stage allows, in its full coat, and the two others wait, thin. Upright: every word fills the page, one after the other. The drop of paint is the full stop of the word that counts */
  const how = (el) => {
    const st = $(".hst", el),
      rows = $$(".stp", st),
      h = rows.map((r) => $("h3", r)),
      sp = h.map((e) => e.firstElementChild),
      dt = rows.map((r) => $(".wt", r)),
      ob = rows.map((r) => $(".ob", r)),
      hot = $(".hot", st),
      dot = $(".dot", st),
      CAP = 0.72,
      TOP = 0.023,
      SB = 0.045,
      F = [
        [24, 30, 14, "%"],
        [95, 16, 26, "svh"],
        [-10, 105, -34, "svh"],
      ],
      R = [-6, 7, -3];
    let P = [],
      Y = [],
      G = [],
      d = 0,
      H = 0,
      T = 0,
      fl = 0,
      g1 = 0,
      pu = 0,
      big = [];
    const size = () => {
      const y = el.getBoundingClientRect().top + scrollY;
      H = innerHeight;
      T = y;
      fl = calm || tall.matches;
      /* how wide every word is, full stop and all, in the size of its own letters */
      const em = h.map((e, i) => {
          e.style.cssText = "font-size:100px;font-weight:800;letter-spacing:-.046em";
          dt[i].style.transform = "";
          return sp[i].getBoundingClientRect().width / 100;
        }),
        vh = Math.min(H, svh()),
        gut = parseFloat(getComputedStyle(rows[0]).paddingLeft) || parseFloat(getComputedStyle(h[0]).left) || 0,
        M = st.clientWidth - 2 * gut;
      if (fl) {
        h.forEach((e, i) => (e.style.fontSize = tall.matches ? px(Math.min((M * 0.985) / em[i], vh * 0.3)) : ""));
      } else {
        const B = dt.map((e) => e.offsetHeight),
          sm = Math.min(vh * 0.13, M * 0.082),
          g2 = vh * 0.056,
          g3 = vh * 0.046,
          hd = Math.max(86, vh * 0.105),
          lo = Math.max(24, vh * 0.045);
        g1 = vh * 0.034;
        pu = Math.min(vh * 0.011, st.clientWidth * 0.0068);
        big = em.map((v, i) =>
          Math.min((M * 0.555) / v, vh * 0.43, (vh - hd - lo - g1 - B[i] - g2 - g3 - 2 * CAP * sm) / CAP),
        );
        /* the three states of the stage: where every word stands, and how large it is, when one of them counts */
        const tot = [];
        G = h.map((_, j) => {
          let q = 0;
          const l = h.map((_, i) => {
            const f = i === j ? big[i] : sm,
              o = [q, f];
            q += CAP * f + (i === j ? g1 + B[i] + g2 : g3);
            return o;
          });
          tot.push(q - (j === h.length - 1 ? g2 : g3));
          return l;
        });
        const t0 = hd + Math.max(0, (vh - hd - lo - Math.max(...tot)) / 2);
        G.forEach((l) => l.forEach((o) => (o[0] += t0)));
        h.forEach((e, i) => (e.style.fontSize = px(big[i])));
      }
      const b = st.getBoundingClientRect();
      P = h.map((e, i) => {
        const q = $(".st", e).getBoundingClientRect(),
          r = e.getBoundingClientRect();
        return fl ? [q.left - b.left, q.top - b.top, q.width] : [q.left - b.left - SB * big[i], G[i][i][0] - TOP * big[i] + q.top - r.top, q.width];
      });
      d = P[0][2];
      Y = h.map((e) => {
        const r = e.getBoundingClientRect();
        return r.top + r.height / 2 + scrollY - H * 0.3;
      });
      h.forEach((e, i) => (e._s = dt[i]._s = sp[i]._s = null));
      ob.forEach((o, i) => {
        o._s = null;
        o.style.transform = `rotate(${R[i]}deg)`;
      });
      dot.style.width = dot.style.height = px(d);
    };
    /* the pile has depth: what lies on top moves most when the mouse moves */
    if (fine && !calm) {
      let mx = 0,
        my = 0,
        cx = 0,
        cy = 0,
        id = 0;
      const t = () => {
        cx += (mx - cx) * 0.08;
        cy += (my - cy) * 0.08;
        ob.forEach(
          (o, i) =>
            (o.style.translate = `${px(-cx * (5 + 8 * i))} ${px(-cy * (4 + 7 * i))}`),
        );
        id =
          Math.abs(mx - cx) + Math.abs(my - cy) > 0.002
            ? requestAnimationFrame(t)
            : 0;
      };
      st.addEventListener(
        "pointermove",
        (e) => {
          mx = (e.clientX / innerWidth) * 2 - 1;
          my = (e.clientY / innerHeight) * 2 - 1;
          id || (id = requestAnimationFrame(t));
        },
        { passive: true },
      );
    }
    const fn = function (p) {
      const y = this.top + p * this.len,
        a = fl
          ? y < Y[1]
            ? (y - Y[0]) / (Y[1] - Y[0])
            : 1 + (y - Y[1]) / (Y[2] - Y[1])
          : Math.max(0, Math.min(2, (y - T) / (H * STEP))),
        c = Math.max(0, Math.min(2, a)),
        i0 = Math.min(1, Math.floor(c)),
        s = ease(map(c - i0, 0.14, 0.86)),
        /* the sheet comes up with the first word still thin */
        u0 = fl ? 1 : ease(map(y, T - H * 0.62, T - H * 0.06)),
        w = (i) => (fl ? ease(c01(1.45 - Math.abs(a - i) * 1.9)) : i === i0 ? 1 - s : i === i0 + 1 ? s : 0);
      rows.forEach((r, i) => {
        const t = w(i),
          g = i ? t : t * u0;
        css(h[i], {
          fontWeight: Math.round(lerp(200, 800, g) / 4) * 4,
        });
        css(sp[i], { "--o": lerp(0.62, 1, t).toFixed(3) });
        if (!fl) {
          const q = lerp(G[i0][i][0], G[i0 + 1][i][0], s),
            f = lerp(G[i0][i][1], G[i0 + 1][i][1], s),
            v = map(t, 0.62, 1);
          css(h[i], { transform: `translate3d(${px(-SB * f)},${px(q - TOP * f)},0) scale(${(f / big[i]).toFixed(5)})` });
          css(dt[i], {
            transform: `translate3d(0,${px(q + CAP * f + g1 + (1 - v) * 18)},0)`,
            "--o": v.toFixed(3),
            pointerEvents: v > 0.5 ? "" : "none",
          });
        } else css(dt[i], { "--o": i ? lerp(0.7, 1, t).toFixed(3) : "1" });
        const e =
            1 -
            out(
              fl
                ? map(y, Y[i] - H * 0.8, Y[i] - H * 0.12)
                : i
                  ? map(a, i - 0.78, i - 0.1)
                  : map(y, T - H * 0.7, T),
            ),
          q = F[i],
          u = fl ? [i % 2 ? 14 : -9, 16, i % 2 ? 9 : -8, "%"] : q,
          /* the phone has the stage to itself until the tin comes, and then makes room for it */
          k = fl || i !== 1 ? 0 : (1 - ease(map(a, 1.15, 1.9))) * -13 * pu;
        css(ob[i], {
          transform: `translate3d(calc(${(u[0] * e).toFixed(2) + u[3]} + ${px(k)}),${(u[1] * e).toFixed(2) + u[3]},0) rotate(${(R[i] + u[2] * e).toFixed(2)}deg) scale(${(1 + 0.1 * e).toFixed(4)})`,
          visibility: e < 1 || fl ? "visible" : "hidden",
        });
      });
      const z = 1 - ease(fl ? map(a, 0.78, 1.3) : map(a, 1, 1.5));
      css(hot, {
        clipPath: z > 0 ? `inset(${(z * 100).toFixed(2)}% 0 0 0)` : "none",
      });
      const f = map(c - i0, 0.4, 0.66),
        q = f > 0 && f < 1 ? Math.sin(f * Math.PI) * 0.22 : 0,
        k = fl
          ? map(a, -0.7, -0.45) *
            (f > 0 && f < 1 ? Math.max(0, Math.abs(2 * f - 1) * 2 - 1) : 1)
          : map(y, T - H * 0.3, T - H * 0.05),
        n = i0 + (f > 0.5),
        X = fl ? P[n][0] : lerp(P[i0][0], P[i0 + 1][0], ease(f)),
        V = fl ? P[n][1] : lerp(P[i0][1], P[i0 + 1][1], f * f),
        m = (fl ? P[n][2] : lerp(P[i0][2], P[i0 + 1][2], f)) / d;
      css(dot, {
        transform: `translate3d(${px(X + ((m - 1) * d) / 2)},${px(V + ((m - 1) * d) / 2)},0) scale(${((1 - q) * k * m).toFixed(3)},${((1 + q) * k * m).toFixed(3)})`,
      });
    };
    /* the keyboard reaches the field while another word counts: the stage goes back to it */
    calm ||
      $("input", el).addEventListener("focus", () => {
        if (!fl && Math.abs(scrollY - T) > H * 0.2) travel(T);
      });
    return { size, fn };
  };
  /* 6. the last full stop. It swells, moves to where the tin stands, and floods the floor */
  const flood = (el) => {
    const pin = $(".fpin", el),
      st = $(".once .st", pin),
      go_ = $(".gout", pin),
      I = $$("img", go_),
      end = $(".end", pin),
      lo = $(".lo", end),
      im = $(".pic img", end),
      pr = $(".pr", pin);
    let W,
      H,
      X0,
      Y0,
      r0,
      X1,
      Y1,
      R,
      mx,
      b,
      ok = 0;
    const size = function () {
      W = end.clientWidth;
      H = end.clientHeight;
      const h = pin.offsetHeight,
        T = tall.matches,
        g = T ? GEO.p : GEO.d,
        u = im.offsetWidth / (T ? 480 : 1920);
      pin.style.top = px(Math.min(0, H - h));
      this.top += h - H;
      this.len -= h - H;
      let x = 0,
        y = 0,
        e = st;
      while (e && e !== pin) {
        x += e.offsetLeft;
        y += e.offsetTop;
        e = e.offsetParent;
      }
      r0 = st.offsetWidth / 2;
      X0 = x + r0;
      Y0 = y + r0 - (h - H);
      X1 = lo.offsetLeft + g.lx * u;
      Y1 = lo.offsetTop + g.ly * u;
      R = g.lr * (T ? 2 : 2.05) * u;
      mx = 1.04 * Math.hypot(Math.max(X1, W - X1), Math.max(Y1, H - Y1));
      b = (2 * R) / 0.75;
      go_.style.setProperty("--gw", px(b));
      go_._s = end._s = null;
    };
    const fn = (p) => {
      const t = map(p, 0.1, 0.9),
        w = map(t, 0.05, 1),
        r = Math.exp(
          lerp(Math.log(r0), Math.log(mx), w * w * (3 - 2 * w) * 0.6 + w * 0.4),
        ),
        a = map(Math.log(r), Math.log(r0), Math.log(R)),
        m = ease(map(a, 0.12, 1)),
        x = lerp(X0, X1, m),
        y = lerp(Y0, Y1, m),
        full = t >= 1,
        on = t > 0;
      css(end, {
        clipPath: full
          ? "none"
          : `circle(${a > 0.14 ? px(r * 0.985) : "0px"} at ${px(x)} ${px(y)})`,
        pointerEvents: t > 0.9 ? "auto" : "none",
      });
      vis(pr, !full);
      if (t > 0.955 !== !!ok) {
        ok = t > 0.955;
        end.classList.toggle("up", ok);
      }
      const q = map(r, R * 1.02, R * 1.75),
        f = 1 - map(r, mx * 0.55, mx * 0.9);
      vis(go_, on && f > 0);
      css(go_, {
        transform: `translate3d(${px(x)},${px(y + pin.offsetHeight - H)},0) scale(${(r / R).toFixed(4)})`,
      });
      css(I[0], { opacity: (map(t, 0, 0.045) * (1 - q)).toFixed(3) });
      css(I[1], { opacity: (map(q, 0, 0.45) * f).toFixed(3) });
    };
    end.addEventListener("focusin", () => {
      if (scrollY < S.L.y() - 8) travel(S.L.y());
    });
    return { size, fn };
  };
  /* the paint is wet: the picture of it lies on a surface that can be touched */
  const wetp = (orig, img) => {
    const cv = $(".wetp", orig),
      gl = cv.getContext("webgl", {
        premultipliedAlpha: true,
        antialias: false,
      });
    if (!gl) return {};
    let id = 0,
      t0 = 0,
      n = 0,
      ok = 0,
      on = 1,
      end = 0;
    const P = [...Array(8)].map(() => [0, 0, -9]);
    const sh = (t, s) => {
        const o = gl.createShader(t);
        gl.shaderSource(o, s);
        gl.compileShader(o);
        return o;
      },
      pr = gl.createProgram();
    gl.attachShader(
      pr,
      sh(
        35633,
        "attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0.,1.);}",
      ),
    );
    gl.attachShader(
      pr,
      sh(
        35632,
        "precision highp float;varying vec2 v;uniform sampler2D t;uniform vec3 q[8];uniform float n;void main(){vec2 p=v*2.-1.,g=vec2(0.);float r=length(p);for(int i=0;i<8;i++){float T=n-q[i].z;if(T>0.&&T<3.){vec2 d=p-q[i].xy;float L=length(d)+.001,w=L-T*.62;g+=d/L*cos(w*30.)*exp(-w*w*46.)*exp(-T*1.55)*min(1.,T*8.);}}float m=smoothstep(1.,.80,r);vec2 u=v+g*.021*m;vec3 c=texture2D(t,vec2(u.x,1.-u.y)).rgb;float h=dot(g,vec2(-.5,.86))*m;c+=max(h,0.)*vec3(.17,.19,.26)-max(-h,0.)*vec3(.05,.06,.16);float a=smoothstep(1.,.985,r);gl_FragColor=vec4(c*a,a);}",
      ),
    );
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, 35714)) return {};
    gl.useProgram(pr);
    const bu = gl.createBuffer();
    gl.bindBuffer(34962, bu);
    gl.bufferData(34962, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), 35044);
    gl.enableVertexAttribArray(0);
    gl.bindAttribLocation(pr, 0, "a");
    const al = gl.getAttribLocation(pr, "a");
    gl.enableVertexAttribArray(al);
    gl.vertexAttribPointer(al, 2, 5126, false, 0, 0);
    const uq = gl.getUniformLocation(pr, "q"),
      un = gl.getUniformLocation(pr, "n");
    const tex = async () => {
      if (!img.complete || !img.naturalWidth) return;
      /* the paint in the picture of the tin: an ellipse, measured in the picture's width */
      const k = +/-(\d+)\.\w+$/.exec(img.currentSrc)[1];
      try {
        const bm = await createImageBitmap(
          await (await fetch(img.currentSrc, { cache: "force-cache" })).blob(),
          Math.round(0.1906 * k),
          Math.round(0.1219 * k),
          Math.round(0.6182 * k),
          Math.round(0.5656 * k),
        );
        const s = Math.min(1100, Math.round(cv.offsetWidth * devicePixelRatio)),
          h = Math.round((s * cv.offsetHeight) / cv.offsetWidth);
        cv.width = s;
        cv.height = h;
        gl.viewport(0, 0, s, h);
        gl.bindTexture(3553, gl.createTexture());
        gl.texImage2D(3553, 0, 6407, 6407, 5121, bm);
        [
          [10241, 9729],
          [10240, 9729],
          [10242, 33071],
          [10243, 33071],
        ].forEach((q) => gl.texParameteri(3553, ...q));
        ok = 1;
      } catch (e) {}
    };
    const draw = (now) => {
      const T = now / 1000;
      gl.uniform3fv(uq, P.flat());
      gl.uniform1f(un, T);
      gl.drawArrays(5, 0, 4);
      cv.style.visibility = "visible";
      if (on && T < end) id = requestAnimationFrame(draw);
      else {
        id = 0;
        cv.style.visibility = "hidden";
      }
    };
    const drop = (x, y) => {
      if (!ok || !on) return;
      const T = performance.now() / 1000;
      P[n++ % 8] = [x, y, T];
      end = T + 3;
      id || (id = requestAnimationFrame(draw));
    };
    let lx = 0,
      ly = 0,
      lt = 0;
    const at = (e, f) => {
      const r = cv.getBoundingClientRect(),
        x = ((e.clientX - r.left) / r.width) * 2 - 1,
        y = 1 - ((e.clientY - r.top) / r.height) * 2;
      if (Math.hypot(x, y) > 1.02) return;
      const t = performance.now();
      if (!f && (t - lt < 70 || Math.hypot(x - lx, y - ly) < 0.07)) return;
      lx = x;
      ly = y;
      lt = t;
      drop(x, y);
    };
    const pin = orig.closest(".pin");
    pin.addEventListener("pointermove", (e) => at(e), { passive: true });
    pin.addEventListener("pointerdown", (e) => at(e, 1), { passive: true });
    img.complete && img.naturalWidth ? tex() : 0;
    img.addEventListener("load", tex);
    /* the tin has just been put down: the paint in it moves */
    const dn = () =>
      requestAnimationFrame(() => {
        const a = img.getAnimations?.()[0];
        a ? a.finished.then(() => drop(0.04, -0.02), () => {}) : setTimeout(() => drop(0.04, -0.02), 1150);
      });
    img.closest(".cam").classList.contains("in") ? dn() : img.addEventListener("load", dn);
    return {
      on: (v) => {
        on = v;
      },
      tex,
    };
  };
  /* the canvas. One weave runs over every section, type and all. It is drawn here, in the screen's own pixels, so the threads are sharp on every screen: light on their upper left, dark on their lower right, no two quite alike */
  const weave = () => {
    const d = devicePixelRatio || 1,
      p = Math.max(3, Math.round(2.9 * d)),
      k = 2 * Math.round(Math.min(480, Math.max(300, 190 * d)) / p / 2),
      N = p * k,
      cv = D.createElement("canvas"),
      X = cv.getContext("2d"),
      q = [7],
      r = () => (q[0] = (q[0] * 16807) % 2147483647) / 2147483647,
      t = 6.28319 / N;
    cv.width = cv.height = N;
    /* every thread has its own weight, and is thicker in some places than in others */ const set =
        () =>
          Array.from({ length: k }, () => {
            const a = 0.82 + 0.26 * r(),
              b = 2 + ((r() * 4) | 0),
              c = 6 + ((r() * 7) | 0),
              e = r() * 6.28,
              f = r() * 6.28,
              o = new Float32Array(N);
            for (let i = 0; i < N; i++)
              o[i] =
                a +
                0.13 * Math.sin(i * t * b + e) +
                0.11 * Math.sin(i * t * c + f);
            return o;
          }),
      A = set(),
      B = set(),
      R1 = [],
      R2 = [];
    for (let i = 0; i < p; i++) {
      const u = ((i + 0.5) / p) * 2 - 1;
      R1[i] = Math.sqrt(1 - u * u * 0.92);
      R2[i] = 0.62 + 0.38 * Math.sqrt(1 - u * u);
    }
    const I = X.createImageData(N, N),
      h = new Float32Array(N * N),
      o = new Float32Array(N * N);
    let s = 0;
    for (let y = 0, n = 0; y < N; y++) {
      const j = (y / p) | 0,
        v = y % p;
      for (let x = 0; x < N; x++, n++) {
        const i = (x / p) | 0,
          u = x % p;
        h[n] = (i + j) & 1 ? A[i][y] * R1[u] * R2[v] : B[j][x] * R1[v] * R2[u];
      }
    }
    for (let y = 0, n = 0; y < N; y++)
      for (let x = 0, m = ((y + 1) % N) * N; x < N; x++, n++)
        s += o[n] = h[n] * 1.17 - h[m + ((x + 1) % N)] * 0.62;
    s /= N * N;
    for (let n = 0; n < N * N; n++) {
      const g = o[n] - s,
        i = n * 4;
      I.data[i] = I.data[i + 1] = I.data[i + 2] = g > 0 ? 255 : 0;
      I.data[i + 3] = Math.min(150, g > 0 ? g * 150 : -g * 125);
    }
    X.putImageData(I, 0, 0);
    cv.toBlob((b) => {
      R.style.setProperty("--wv", `url(${URL.createObjectURL(b)})`);
      R.style.setProperty("--wz", N / d + "px");
    });
  };
  /* start */
  const go = () => {
    weave();
    const lt = () => {
      removeEventListener("scroll", lt);
      load($(".tbl"));
      A.ro.near();
    };
    /* the paint behind the first screen is seen from the first pixel of scroll: it is fetched at once */
    load($(".hole"));
    $$("[data-r]").forEach(split);
    $$("[data-r],.rule").forEach((e) =>
      calm ? e.classList.add("in") : see.observe(e),
    );
    const wp = calm ? {} : wetp($(".tin"), $(".tin .t")),
      pin = $(".pin"),
      /* still: the offer is a part of the page like any other, between the first screen and the table */
      flat = calm && $(".hole", pin);
    flat && flat.remove();
    const A = dive(pin, wp),
      W = wall($(".wall")),
      C = reel($(".show")),
      Hw = how($(".how")),
      L = flood($(".fin"));
    $$(".wall,.show,.how,.fin").forEach((e) => far.observe(e));
    /* the typefaces of the sites are not asked for before the line that uses them is two screens away */
    const faces = () => {
      const f = $("#tf");
      if (f.media === "all") return;
      f.media = "all";
      Promise.all(
        $$(".work [style*='T-']").map((e) => D.fonts.load("40px " + e.style.fontFamily.split(",")[0], e.textContent)),
      ).then(calm ? () => C.size.call({ top: 0, len: 1 }) : again, () => {});
    };
    new IntersectionObserver(
      (e, o) => {
        if (e[0].isIntersecting) {
          o.disconnect();
          faces();
        }
      },
      { rootMargin: "220% 0px" },
    ).observe($(".work"));
    calm ||
      (addEventListener("scroll", lt, { passive: true }), setTimeout(lt, 3500));
    if (calm) {
      A.size();
      A.fn(0);
      W.size();
      W.fn(1);
      Hw.size();
      $$(".stp h3").forEach((e) => (e.style.fontWeight = 800));
      $$(".stp h3 span,.wt").forEach((e) => e.style.setProperty("--o", 1));
      $(".dot").remove();
      $$(".stp h3 .st").forEach((e) => (e.style.background = "var(--blue)"));
      addEventListener("resize", () => {
        A.size();
        A.fn(0);
        W.size();
        W.fn(1);
        Hw.size();
      });
      const p2 = pin.cloneNode(true),
        b2 = $(".base", p2);
      $(".wetp", p2).remove();
      b2.innerHTML = '<p style="grid-column:1/-1"></p>';
      pin.after(p2);
      flat.classList.add("flat");
      flat.removeAttribute("style");
      pin.after(flat);
      load(flat);
      const B = dive(p2, { still: 1 }),
        z = () => {
          B.size();
          B.fn(1);
        };
      load($(".tbl", p2));
      z();
      B.ro.near();
      addEventListener("resize", z);
      $(".tin .t").addEventListener("load", () => {
        A.size();
        A.fn(0);
        z();
      });
      return;
    }
    /* type that is about to slide under the header goes quiet before it gets there */ [
      [".how", ".stp h3,.stp .wt,.dot"],
      [".know", "summary,.qa p"],
    ].forEach(([a, b]) => {
      const e = $(a),
        l = $$(b, e);
      scene(
        e,
        () => {
          const t = l.map(
            (x) =>
              x.getBoundingClientRect().top - (x.className === "dot" ? 40 : 0),
          );
          l.forEach((x, i) =>
            css(x, { "--v": c01((t[i] - 6) / 56).toFixed(2) }),
          );
        },
        { pass: 1, lag: 0 },
      );
    });
    [
      [".wall", ".wst"],
      [".fin", ".fpin"],
    ].forEach(([a, b]) => {
      const e = $(a),
        s = $(b);
      scene(
        e,
        () => {
          const t = px(
            Math.min(
              innerWidth * 0.028 + 8,
              44,
              Math.max(0, e.getBoundingClientRect().top) * 0.5,
            ),
          );
          /* while it sinks under the next sheet, the corners belong to that move */
          s._k > 0 || css(s, { borderRadius: `${t} ${t} 0 0` });
        },
        { pass: 1, lag: 0 },
      );
    });
    $$("[data-coat]").forEach((e) => {
      scene(
        e,
        () => {
          const r = e.getBoundingClientRect(),
            t = c01(1.16 - (r.top + r.height * 0.5) / (innerHeight * 0.8)),
            q = ease(map(t, 0.16, 0.62)),
            b = 1 - map(t, 0.1, 0.42);
          css(e, {
            "--dt": out(map(t, 0.5, 0.8)).toFixed(3),
            /* and it goes quiet before it slides under the menu */
            opacity: c01((r.bottom - 84) / (r.height * 0.62)).toFixed(3),
            fontWeight: Math.round(lerp(200, 800, q) / 4) * 4,
            filter: b > 0.02 ? `blur(${(b * (fine ? 10 : 6)).toFixed(1)}px)` : "none",
          });
        },
        { pass: 1, lag: 0 },
      );
    });
    scene($(".dive"), A.fn, { size: A.size, cover: 1, lag: fine ? 110 : 70 });
    S.A = S[S.length - 1];
    scene($(".wall"), W.fn, {
      size: W.size,
      cover: 1.58,
      lag: fine ? 110 : 70,
    });
    scene($(".show"), C.fn, { size: C.size, cover: 0, lag: fine ? 100 : 64 });
    scene($(".show"), C.near, { pass: 1, lag: 0 });
    /* what is being covered sinks a little and goes darker, like a sheet under the next one */
    [
      [".pin", ".wall"],
      [".wst", ".work"],
      [".spin", ".how"],
    ].forEach(([a, b]) => {
      const e = $(a),
        n = $(b),
        d = D.createElement("i");
      d.className = "dmo";
      d.setAttribute("aria-hidden", "true");
      e.append(d);
      SK.push(e);
      scene(
        n,
        () => {
          const c = c01(1 - n.getBoundingClientRect().top / innerHeight),
            q = ease(c),
            t = px(q * Math.min(innerWidth * 0.028 + 8, 44));
          css(d, { opacity: (q * 0.42).toFixed(3) });
          css(e, {
            transform:
              q > 0.004 ? `scale(${(1 - q * 0.045).toFixed(4)})` : "none",
          });
          (q > 0 || e._k > 0) && css(e, { borderRadius: `${t} ${t} 0 0` });
          e._k = q;
        },
        { pass: 1, lag: 0 },
      );
    });
    scene($(".how"), Hw.fn, { size: Hw.size, pass: 1 });
    scene($(".fin"), L.fn, { size: L.size, cover: 0, lag: fine ? 110 : 70 });
    S.L = S[S.length - 1];
    S.wk = () => C.top();
    laid = C.rail;
    /* the first screen is shut or open, and the last full stop is a full stop or the whole floor. If the scroll comes to rest in between, it goes on to the nearer of the two, the way it was going */
    {
      let tm = 0,
        dn = 0,
        ly = scrollY,
        dir = 1;
      const o = A.fn.open,
        settle = () => {
          if (dn) return;
          /* something is still moving the page: look again when it has come to rest */
          if (run || RAIL.busy()) return later();
          const a = S.A,
            p = (scrollY - a.top) / a.len,
            l = S.L,
            q = (scrollY - l.top) / l.len;
          if (p > o * 0.035 && p < o * 0.985)
            travel(
              a.top + a.len * ((dir > 0 ? p > o * 0.05 : p > o * 0.9) ? A.fn.rest : 0),
              0,
              ease,
              900,
            );
          if (q > 0.11 && q < 0.87) travel((dir > 0 ? q > 0.13 : q > 0.8) ? l.y() : l.top, 0, ease, 1000);
        },
        later = () => {
          clearTimeout(tm);
          tm = setTimeout(settle, fine ? 170 : 150);
        };
      addEventListener(
        "scroll",
        () => {
          const y = scrollY;
          if (Math.abs(y - ly) > 1) {
            dir = y > ly ? 1 : -1;
            ly = y;
          }
          later();
        },
        { passive: true },
      );
      ["touchstart", "touchend", "touchcancel"].forEach((t) =>
        addEventListener(
          t,
          (e) => {
            dn = e.touches.length;
            dn ? clearTimeout(tm) : later();
          },
          { passive: true },
        ),
      );
    }
    if (location.hash === "#free")
      setTimeout(() => scrollTo(0, S.A.top + S.A.len * A.fn.rest), 300);
    S.L.y = () => S.L.top + S.L.len * 0.93;
    if (/^#(send|kontakt)$/.test(location.hash))
      setTimeout(() => scrollTo(0, S.L.y()), 300);
    addEventListener("scroll", kick, { passive: true });
    let rw = 0,
      rh = 0;
    const rs = () => {
      const w = innerWidth,
        h = $(".pin").clientHeight;
      if (w !== rw || h !== rh) {
        rw = w;
        rh = h;
      }
      again();
    };
    addEventListener("resize", rs);
    new ResizeObserver(rs).observe(D.body);
    D.fonts?.ready.then(rs);
    again();
  };
  D.fonts
    ? Promise.race([
        D.fonts.load("800 40px Manrope"),
        new Promise((r) => setTimeout(r, 1200)),
      ]).then(() => requestAnimationFrame(go), go)
    : go();
  /* the header */
  const hd = $("#hd");
  let ly = 0;
  const head = () => {
    const y = scrollY,
      d = y - ly;
    if (Math.abs(d) < 4 && y > 8) return;
    ly = y;
    const s = S.L,
      on =
        s &&
        (innerWidth < 768
          ? (y > S.wk() - innerHeight * 0.06 && y < s.top + s.len * 0.42) ||
            Math.abs(y - S.A.top - S.A.len * S.A.fn.rest) < innerHeight * 0.3
          : y > S.A.top + S.A.len * S.A.fn.rest * 0.8 && y < S.L.y() - innerHeight * 0.2);
    hd.classList.toggle("pill", y > innerHeight * 0.35);
    hd.classList.toggle("away", d > 0 && y > 40 && !on);
  };
  addEventListener("scroll", head, { passive: true });
  hd.addEventListener("focusin", () => hd.classList.remove("away"));
  /* a notched wheel lands softly over exactly the distance it asked for. Trackpads, touch and keys stay native */
  let run = 0,
    to = 0,
    fr = 0,
    t0 = 0,
    ms = 900,
    ez = 0,
    then = 0;
  const max = () => R.scrollHeight - innerHeight,
    step = (n) => {
      const x = Math.min(1, (n - t0) / ms);
      scrollTo(0, lerp(fr, to, (ez || out)(x)));
      if (x < 1) run = requestAnimationFrame(step);
      else {
        run = 0;
        scrollTo(0, to);
        snap(1);
        then && then();
        then = 0;
      }
    },
    stop = () => {
      run && cancelAnimationFrame(run);
      run = 0;
      RAIL.stop();
    },
    snap = (v) => {
      if (!fine) R.style.scrollSnapType = v ? "" : "none";
    },
    travel = (y, cb, e, m) => {
      RAIL.stop();
      then = cb || 0;
      if (calm) {
        scrollTo(0, y);
        then && then();
        then = 0;
        return;
      }
      snap(0);
      fr = scrollY;
      to = Math.max(0, Math.min(max(), y));
      t0 = performance.now();
      ms = m || 1300;
      ez = e || 0;
      run || (run = requestAnimationFrame(step));
    };
  /* the cards are stops. One notch, one arrow key or one swipe is one card, and inside the page that opens it is one step of the story. Whoever keeps scrolling keeps moving. Coming to rest between two stops ends at one of them */
  const RAIL = (() => {
    let L = [],
      A = 0,
      Z = 0,
      f0 = 0,
      f1 = 0,
      id = 0,
      x = 0,
      v = 0,
      y1 = 0,
      last = 0,
      bo = 1,
      dir = 1,
      ly = -1,
      tm = 0,
      on = -1,
      down = 0;
    const near = (y) => L.findIndex((s) => Math.abs(s[0] - y) <= 2),
      end = () => {
        id && cancelAnimationFrame(id);
        id = 0;
        v = 0;
        bo = 1;
        snap(1);
      },
      frame_ = (n) => {
        const dt = Math.max(1, Math.min(64, n - last));
        last = n;
        const d = y1 - x,
          s = Math.sign(d),
          a = Math.abs(d);
        let j = L.findIndex((q) => q[0] > x + s * 0.5);
        if (j < 1) j = j < 0 ? L.length - 1 : 1;
        const vm = L[j][1] * bo,
          w = s * Math.min(vm, a / 165);
        v +=
          (w - v) *
          (1 - Math.exp(-dt / (Math.abs(w) > Math.abs(v) ? 120 : 55)));
        x += v * dt;
        if ((y1 - x) * s <= 0 || a < 0.6) {
          id = 0;
          v = 0;
          bo = 1;
          scrollTo(0, y1);
          snap(1);
          return;
        }
        scrollTo(0, x);
        id = requestAnimationFrame(frame_);
      },
      go = (y) => {
        if (run) {
          cancelAnimationFrame(run);
          run = 0;
          then = 0;
        }
        y1 = Math.max(0, Math.min(max(), y));
        if (!id) {
          x = scrollY;
          v = 0;
          last = performance.now();
          snap(0);
          id = requestAnimationFrame(frame_);
        }
      },
      /* one step up or down. False: this is not ours, scroll as usual */
      by = (s) => {
        if (!L.length) return 0;
        const y = id ? y1 : run ? to : scrollY,
          H = innerHeight;
        if (
          s > 0 ? y < A - H * 0.3 || y >= Z - 2 : y <= A + 2 || y > Z + H * 0.3
        )
          return 0;
        if (id && Math.sign(y1 - x) === s) {
          const i = near(y1),
            p = L[i - s],
            r = Math.abs(y1 - x);
          if (r > (p ? Math.abs(y1 - p[0]) * 0.4 : 40)) {
            bo = Math.min(2.4, bo + 0.14);
            return 1;
          }
        }
        const k =
          s > 0
            ? L.findIndex((q) => q[0] > y + 2)
            : L.findLastIndex((q) => q[0] < y - 2);
        if (k < 0) return 0;
        go(L[k][0]);
        return 1;
      },
      rest = () => {
        if (down || id || run || !L.length) return;
        const y = scrollY,
          H = innerHeight;
        if (y < A - H * 0.22 || y > Z || near(y) >= 0) {
          snap(1);
          return;
        }
        let k = L.findIndex((q) => q[0] > y);
        const p = k ? L[k - 1][0] : A - H,
          n = L[k][0],
          q = (y - p) / (n - p);
        go(k && (dir > 0 ? q < 0.16 : q < 0.84) ? p : n);
      };
    addEventListener(
      "scroll",
      () => {
        const y = scrollY;
        if (Math.abs(y - ly) > 1) {
          dir = y > ly ? 1 : -1;
          ly = y;
        }
        on = near(y);
        clearTimeout(tm);
        if (!id && !run && !calm) tm = setTimeout(rest, fine ? 150 : 130);
      },
      { passive: true },
    );
    /* a flick has its own speed and the browser finds the next stop. A slow, short drag has none and would spring back: it goes on to the next stop too. A finger on a step that is still playing holds it: past its end means the next one, the other way means back, and a tap lets it play on */
    let ty = 0,
      cy = 0,
      ct = 0,
      sp = 0,
      tg = -1;
    addEventListener(
      "touchmove",
      (e) => {
        const y = e.touches[0].clientY,
          n = e.timeStamp,
          d = Math.max(1, n - ct);
        sp = lerp(sp, (cy - y) / d, Math.min(1, d / 45));
        cy = y;
        ct = n;
      },
      { passive: true },
    );
    ["touchstart", "touchend", "touchcancel"].forEach((t) =>
      addEventListener(
        t,
        (e) => {
          down = e.touches.length;
          if (t === "touchstart" && down === 1) {
            ty = scrollY;
            cy = e.touches[0].clientY;
            ct = e.timeStamp;
            sp = 0;
            tg = -1;
            if (run && !fine) {
              cancelAnimationFrame(run);
              run = 0;
              then = 0;
            }
            if (id) {
              tg = y1;
              cancelAnimationFrame(id);
              id = 0;
              v = 0;
              bo = 1;
            }
          }
          if (!down) {
            clearTimeout(tm);
            tm = setTimeout(rest, 130);
            const y = scrollY,
              H = innerHeight,
              d = y - ty,
              s = Math.sign(d),
              a = Math.abs(d),
              g = tg,
              n0 = near(ty);
            tg = -1;
            if (
              t !== "touchend" ||
              calm ||
              run ||
              !L.length ||
              !s ||
              Math.abs(e.timeStamp - ct > 90 ? 0 : sp) >= 0.4
            )
              return;
            let k = -9;
            if (g >= 0) {
              const i = near(g),
                q = Math.sign(g - ty) || s,
                o = i - q;
              k =
                s === q || a < H * 0.06
                  ? (y - g) * q > 2
                    ? i + q
                    : i
                  : L[o] && (y - L[o][0]) * s > 2
                    ? o + s
                    : o;
              if (s === q) bo = 1.7;
            } else if (a > H * 0.13)
              k =
                n0 >= 0
                  ? n0 + s
                  : ty > A && ty < Z
                    ? s > 0
                      ? L.findIndex((q) => q[0] > y + 2)
                      : L.findLastIndex((q) => q[0] < y - 2)
                    : -9;
            if (k > -9 && k < L.length) go(k < 0 ? A - H * 0.6 : L[k][0]);
          }
        },
        { passive: true },
      ),
    );
    return {
      by,
      go,
      stop: end,
      busy: () => id,
      get size() {
        return L.length;
      },
      skip() {
        const k = L.findIndex((s) => s[0] > f1 + 2);
        travel(L[k][0]);
      },
      /* stops come as [where, how far it is from the one before]. Cards go by in about a second, the story at its own pace */
      set(l, a, b) {
        /* the browser may have moved the page already, so this goes by the stop that was last seen */
        const goal = id ? near(y1) : -1,
          was = on;
        L = l.map(([y, d]) => [
          y,
          d ? Math.max(0.7, d / 600) : (((b - a) / 7) * 0.92) / 1000,
        ]);
        A = L[0][0];
        Z = L[L.length - 1][0];
        f0 = a;
        f1 = b;
        /* the window got another size: whoever stood on a stop still stands on it, and whoever was on the way gets there */
        if (goal >= 0 && L[goal]) y1 = L[goal][0];
        else if (was >= 0 && L[was] && near(scrollY) < 0 && !id && !run) scrollTo(0, L[was][0]);
        on = near(scrollY);
        if (!fine) {
          const w = $(".work"),
            o = w.getBoundingClientRect().top + scrollY;
          const m = $$(".sn", w);
          let k = 0;
          /* the last stop is only a landing: from there on the page is free */ L.slice(
            0,
            -1,
          ).forEach(([y]) => {
            let e = m[k++];
            if (!e) {
              e = D.createElement("i");
              e.className = "sn";
              w.append(e);
            }
            css(e, {
              top: px(y - o),
              height: "1px",
              scrollSnapStop: y > a + 1 && y < b + 1 ? "normal" : "always",
            });
          });
          R.classList.add("snp");
        }
      },
      lim(y, t) {
        return !L.length
          ? t
          : t > y
            ? y < A && t > A - innerHeight * 0.3
              ? A
              : t
            : y > Z && t < Z + innerHeight * 0.3
              ? Z
              : t;
      },
    };
  })();
  /* the first screen works like a door: one notch opens it onto the offer, and one notch back from there shuts it. So does the last full stop: one notch, and it is the floor */
  const door = (d) => {
    const a = S.A,
      l = S.L;
    if (!a) return 0;
    const y = run ? to : scrollY,
      o = a.top + a.len * a.fn.open,
      r = a.top + a.len * a.fn.rest,
      e = l.y();
    if (d > 0 ? y < o * 0.985 : y <= r + 2 && y > a.top) travel(d > 0 ? r : a.top, 0, io, 1250);
    else if (d > 0 ? y >= l.top - 2 && y < e - 2 : y > l.top + 2 && y <= e + 2) travel(d > 0 ? e : l.top, 0, io, 1500);
    else return 0;
    return 1;
  };
  if (fine && !calm) {
    let lt = 0,
      wh = 0;
    addEventListener(
      "wheel",
      (e) => {
        if (
          e.ctrlKey ||
          e.metaKey ||
          e.shiftKey ||
          e.deltaX ||
          e.defaultPrevented
        )
          return;
        const n = performance.now(),
          d =
            e.deltaY *
            (e.deltaMode === 1 ? 40 : e.deltaMode === 2 ? innerHeight : 1);
        if (n - lt > 160) wh = Math.abs(d) >= 50;
        lt = n;
        if (!wh) {
          /* the last breath of a trackpad must not stop the landing */ if (
            RAIL.busy() &&
            Math.abs(d) < 4
          ) {
            e.preventDefault();
            return;
          }
          stop();
          return;
        }
        e.preventDefault();
        then = 0;
        if (door(Math.sign(d)) || RAIL.by(Math.sign(d))) return;
        RAIL.stop();
        const y = run ? to : scrollY;
        fr = scrollY;
        to = Math.max(0, Math.min(max(), RAIL.lim(y, y + d)));
        t0 = n;
        ms = 900;
        ez = 0;
        run || (run = requestAnimationFrame(step));
      },
      { passive: false },
    );
    ["pointerdown", "touchstart"].forEach((t) =>
      addEventListener(t, stop, { passive: true }),
    );
    addEventListener("keydown", (e) => {
      const s = {
        ArrowDown: 1,
        PageDown: 1,
        " ": e.shiftKey ? -1 : 1,
        ArrowUp: -1,
        PageUp: -1,
      }[e.key];
      if (
        s &&
        !e.defaultPrevented &&
        !e.altKey &&
        !e.ctrlKey &&
        !e.metaKey &&
        !/^(INPUT|TEXTAREA|SELECT|BUTTON|SUMMARY)$/.test(e.target.tagName) &&
        RAIL.by(s)
      ) {
        e.preventDefault();
        return;
      }
      stop();
    });
  }
  addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]:not(.skip)');
    if (!a) return;
    /* the button on the first screen opens the screen: it goes to where the offer stands still */
    const h = a.dataset.to ? "#" + a.dataset.to : a.getAttribute("href"),
      t = $(h);
    if (!t) return;
    e.preventDefault();
    history.pushState(null, "", h);
    const f = t.id === "free",
      s = t.id === "send";
    travel(
      f && S.A
        ? S.A.top + S.A.len * S.A.fn.rest
        : s && S.L
          ? S.L.y()
          : t.getBoundingClientRect().top +
            scrollY -
            (parseFloat(getComputedStyle(t).scrollMarginTop) || 0),
      () => {
        const i = (s || (f && fine)) && $("input", t);
        i
          ? i.focus({ preventScroll: true })
          : f || ((t.tabIndex = -1), t.focus({ preventScroll: true }));
      },
    );
  });
  /* the visitor's own address, on the lid, while it is typed */
  const F = $$("form"),
    url = $$("[data-url]"),
    name = (v) => {
      const s = v
        .trim()
        .toLowerCase()
        .replace(/^https?:\/\//, "")
        .replace(/^www\./, "")
        .split(/[/?#\s]/)[0]
        .slice(0, 32);
      url.forEach((e) => {
        e.textContent = s || T.ph;
        const l = (s || T.ph).length;
        e.style.setProperty(
          "--ls",
          Math.min(31, Math.max(13, (31 * 12.1) / l)).toFixed(1),
        );
      });
    };
  F.forEach((f) => {
    const n = $("input", f),
      say = $(".say", f);
    n.addEventListener("input", () => {
      name(n.value);
      F.forEach((o) => {
        if (o !== f) $("input", o).value = n.value;
        /* in the large field a long address gets smaller letters, so it can be read whole */
        o.style.setProperty("--fq", Math.max(0.4, Math.min(1, 15.5 / Math.max(1, n.value.length))).toFixed(3));
      });
      say.textContent = "";
    });
    f.addEventListener("submit", (e) => {
      e.preventDefault();
      const v = n.value.trim(),
        bad = v.length < 3;
      n.setAttribute("aria-invalid", bad);
      say.classList.toggle("bad", bad);
      say.textContent = bad ? T.err : T.ok;
      if (bad) {
        n.focus();
        return;
      }
      location.href =
        "mailto:hei@folkestad.design?subject=" +
        encodeURIComponent(T.subj) +
        "&body=" +
        encodeURIComponent(T.body.replace("{x}", v));
    });
  });
  name("");
  /* over a card the pointer becomes a drop of paint. Buttons lean towards it, and the last word breathes */
  if (fine && !calm) {
    const dr = $(".drop"),
      tx = dr.firstChild;
    let x = 0,
      y = 0,
      X = 0,
      Y = 0,
      k = 0,
      K = 0,
      id = 0;
    const tick = () => {
      X += (x - X) * 0.2;
      Y += (y - Y) * 0.2;
      k += (K - k) * 0.16;
      const v = Math.hypot(x - X, y - Y),
        a = Math.atan2(y - Y, x - X),
        s = Math.min(0.28, v / 420);
      dr.style.transform = `translate3d(${px(X)},${px(Y)},0) rotate(${a}rad) scale(${(k * (1 + s)).toFixed(3)},${(k * (1 - s)).toFixed(3)})`;
      tx.style.transform = `rotate(${-a}rad)`;
      dr.style.visibility = k > 0.01 ? "visible" : "hidden";
      id = K || k > 0.01 ? requestAnimationFrame(tick) : 0;
    };
    $$(".ph").forEach((c) => {
      c.addEventListener("pointerenter", (e) => {
        if (k < 0.05) {
          X = e.clientX;
          Y = e.clientY;
        }
        K = R.classList.contains("inn") ? 0 : 1;
        id || (id = requestAnimationFrame(tick));
      });
      c.addEventListener("pointermove", (e) => {
        x = e.clientX;
        y = e.clientY;
        const o = !R.classList.contains("inn");
        if (o != K) {
          K = +o;
          id || (id = requestAnimationFrame(tick));
        }
      });
      c.addEventListener("pointerleave", () => {
        K = 0;
      });
    });
    addEventListener(
      "scroll",
      () => {
        if (
          K &&
          (R.classList.contains("inn") ||
            !D.elementFromPoint(x, y)?.closest(".ph"))
        )
          K = 0;
      },
      { passive: true },
    );
    $$(".b").forEach((b) => {
      b.addEventListener("pointermove", (e) => {
        const r = b.getBoundingClientRect();
        b.style.translate = `${((e.clientX - r.left - r.width / 2) * 0.12).toFixed(1)}px ${((e.clientY - r.top - r.height / 2) * 0.2).toFixed(1)}px`;
      });
      b.addEventListener("pointerleave", () => {
        b.animate(
          [
            { translate: getComputedStyle(b).translate },
            { translate: "0px 0px" },
          ],
          { duration: 600, easing: "cubic-bezier(.16,1,.3,1)" },
        );
        b.style.translate = "";
      });
    });
    const big = $(".big"),
      ls = $$("span", big).map((e) => ({ e, w: 800, t: 800 }));
    let on = 0,
      bx = 0,
      bi = 0;
    const br = () => {
      let live = 0;
      const cs = ls.map((l) => {
        const r = l.e.getBoundingClientRect();
        return r.left + r.width / 2;
      });
      ls.forEach((l, i) => {
        const q = on
          ? Math.max(0, 1 - Math.abs(bx - cs[i]) / (innerWidth * 0.2))
          : 0;
        l.t = 800 - 600 * ease(q);
        l.w += (l.t - l.w) * 0.14;
        if (Math.abs(l.t - l.w) > 1) live = 1;
      });
      ls.forEach((l) => (l.e.style.fontWeight = Math.round(l.w)));
      bi = live || on ? requestAnimationFrame(br) : 0;
    };
    big.addEventListener("pointermove", (e) => {
      on = 1;
      bx = e.clientX;
      bi || (bi = requestAnimationFrame(br));
    });
    big.addEventListener("pointerleave", () => {
      on = 0;
    });
  }
})();
