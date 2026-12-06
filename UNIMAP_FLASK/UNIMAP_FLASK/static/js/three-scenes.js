/* UNIMAP — Three.js 3D сахналары: ғарыштық планета (Dashboard) және 3D мектеп ғимараты (Navigator) */
(function () {
  "use strict";
  const U = (window.UNIMAP = window.UNIMAP || {});

  function makeRenderer(canvas) {
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    return renderer;
  }

  function fit(renderer, camera, canvas) {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    if (canvas.width !== Math.floor(w * renderer.getPixelRatio()) || canvas.height !== Math.floor(h * renderer.getPixelRatio())) {
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
  }

  function webglOk() {
    try {
      const c = document.createElement("canvas");
      return !!(window.WebGLRenderingContext && (c.getContext("webgl") || c.getContext("experimental-webgl")));
    } catch (e) { return false; }
  }

  /* ---------- Dashboard: планета + сақина + орбиталар ---------- */
  U.heroPlanet = function (canvas) {
    if (!canvas || !window.THREE || !webglOk()) return;
    const renderer = makeRenderer(canvas);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
    camera.position.set(0, 0.6, 7.5);

    const planetMat = new THREE.MeshStandardMaterial({ color: 0x6d4dff, emissive: 0x1b0f66, roughness: 0.45, metalness: 0.3, flatShading: true });
    const planet = new THREE.Mesh(new THREE.IcosahedronGeometry(1.55, 3), planetMat);
    scene.add(planet);

    const wire = new THREE.Mesh(new THREE.IcosahedronGeometry(1.62, 2),
      new THREE.MeshBasicMaterial({ color: 0x22d3ee, wireframe: true, transparent: true, opacity: 0.25 }));
    scene.add(wire);

    const ring = new THREE.Mesh(new THREE.TorusGeometry(2.6, 0.035, 16, 160),
      new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.8 }));
    ring.rotation.x = Math.PI / 2.4;
    scene.add(ring);
    const ring2 = new THREE.Mesh(new THREE.TorusGeometry(3.1, 0.015, 16, 160),
      new THREE.MeshBasicMaterial({ color: 0xf472b6, transparent: true, opacity: 0.55 }));
    ring2.rotation.x = Math.PI / 2.1;
    ring2.rotation.y = 0.4;
    scene.add(ring2);

    const moons = [];
    [[2.6, 0x22d3ee, 0.12, 0.9], [3.1, 0xf472b6, 0.09, -0.6], [2.6, 0xfbbf24, 0.08, 0.5]].forEach(([r, c, s, sp], i) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(s, 16, 16), new THREE.MeshBasicMaterial({ color: c }));
      m.userData = { r, sp, off: i * 2.1, tilt: i === 1 ? ring2.rotation.x : ring.rotation.x };
      scene.add(m);
      moons.push(m);
    });

    const pts = new THREE.BufferGeometry();
    const N = 700, pos = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) {
      const r = 3.5 + Math.random() * 6, th = Math.random() * Math.PI * 2, ph = Math.acos(2 * Math.random() - 1);
      pos[i * 3] = r * Math.sin(ph) * Math.cos(th);
      pos[i * 3 + 1] = r * Math.sin(ph) * Math.sin(th) * 0.6;
      pos[i * 3 + 2] = r * Math.cos(ph);
    }
    pts.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const dust = new THREE.Points(pts, new THREE.PointsMaterial({ color: 0xc4b5fd, size: 0.03, transparent: true, opacity: 0.8 }));
    scene.add(dust);

    scene.add(new THREE.AmbientLight(0x6070ff, 0.6));
    const key = new THREE.PointLight(0x22d3ee, 2.2, 30);
    key.position.set(5, 3, 5);
    scene.add(key);
    const rim = new THREE.PointLight(0xf472b6, 1.6, 30);
    rim.position.set(-5, -2, 2);
    scene.add(rim);

    let mx = 0, my = 0;
    canvas.parentElement.addEventListener("pointermove", (e) => {
      const r = canvas.getBoundingClientRect();
      mx = ((e.clientX - r.left) / r.width - 0.5) * 2;
      my = ((e.clientY - r.top) / r.height - 0.5) * 2;
    });

    const clock = new THREE.Clock();
    (function loop() {
      const t = clock.getElapsedTime();
      fit(renderer, camera, canvas);
      planet.rotation.y = t * 0.25;
      planet.rotation.x = Math.sin(t * 0.3) * 0.1;
      wire.rotation.y = -t * 0.12;
      dust.rotation.y = t * 0.02;
      moons.forEach((m) => {
        const a = t * m.userData.sp + m.userData.off;
        const x = Math.cos(a) * m.userData.r, z = Math.sin(a) * m.userData.r;
        m.position.set(x, z * Math.cos(m.userData.tilt), z * Math.sin(m.userData.tilt));
      });
      camera.position.x += (mx * 0.8 - camera.position.x) * 0.04;
      camera.position.y += (0.6 - my * 0.5 - camera.position.y) * 0.04;
      camera.lookAt(0, 0, 0);
      renderer.render(scene, camera);
      requestAnimationFrame(loop);
    })();
  };

  /* ---------- Navigator: 3D ғимарат (қабаттар) ---------- */
  U.building3d = function (canvas) {
    if (!canvas || !window.THREE || !webglOk()) return null;
    const renderer = makeRenderer(canvas);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
    camera.position.set(7, 6, 9);
    camera.lookAt(0, 1.2, 0);
    scene.add(new THREE.AmbientLight(0x8090ff, 0.8));
    const light = new THREE.DirectionalLight(0xffffff, 0.8);
    light.position.set(5, 10, 6);
    scene.add(light);

    const group = new THREE.Group();
    scene.add(group);
    const floors = [];
    for (let i = 0; i < 3; i++) {
      const mat = new THREE.MeshStandardMaterial({ color: 0x7c5cff, transparent: true, opacity: 0.25, roughness: 0.3, metalness: 0.2 });
      const slab = new THREE.Mesh(new THREE.BoxGeometry(6, 0.9, 2.6), mat);
      slab.position.y = i * 1.15;
      const edges = new THREE.LineSegments(new THREE.EdgesGeometry(slab.geometry),
        new THREE.LineBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.7 }));
      slab.add(edges);
      group.add(slab);
      floors.push(slab);
    }
    const stairs = new THREE.Mesh(new THREE.BoxGeometry(0.6, 3.3, 0.6),
      new THREE.MeshStandardMaterial({ color: 0xfbbf24, transparent: true, opacity: 0.55 }));
    stairs.position.set(0, 1.15, -0.7);
    group.add(stairs);
    const grid = new THREE.GridHelper(14, 28, 0x3b3f8f, 0x1f2460);
    grid.position.y = -0.5;
    scene.add(grid);

    let active = 0;
    function setFloor(n) {
      active = n - 1;
      floors.forEach((f, i) => {
        f.material.opacity = i === active ? 0.75 : 0.18;
        f.material.color.setHex(i === active ? 0x22d3ee : 0x7c5cff);
      });
    }
    setFloor(1);

    let drag = false, lastX = 0, rotY = -0.3;
    canvas.addEventListener("pointerdown", (e) => { drag = true; lastX = e.clientX; });
    addEventListener("pointerup", () => (drag = false));
    canvas.addEventListener("pointermove", (e) => { if (drag) { rotY += (e.clientX - lastX) * 0.01; lastX = e.clientX; } });

    const clock = new THREE.Clock();
    (function loop() {
      const t = clock.getElapsedTime();
      fit(renderer, camera, canvas);
      if (!drag) rotY += 0.003;
      group.rotation.y = rotY;
      floors.forEach((f, i) => { f.position.y = i * 1.15 + (i === active ? Math.sin(t * 2) * 0.05 + 0.08 : 0); });
      renderer.render(scene, camera);
      requestAnimationFrame(loop);
    })();
    return { setFloor };
  };
})();
