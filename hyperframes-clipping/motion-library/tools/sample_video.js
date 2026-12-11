// Capture à cadence fixe d'une vidéo, sans télécharger le fichier. À coller dans browser_run_code_unsafe, en remplissant `jobs`.
// `require` n'existe pas dans cet outil : le code doit être collé tel quel. Une URL .mp4 directe s'ouvre dans le lecteur de Chrome.
// Sur YouTube : ouvrir /shorts/<id> avec waitUntil 'commit', attendre 6 s, puis prendre la première vidéo qui a une source.
async (page) => {
  const jobs = [{ url: 'https://exemple/video.mp4', name: '99_nom', fps: 6, t0: 0, t1: 20 }];
  const root = 'D:/hyperframes-clipping/motion-library/evidence/refs/';
  await page.setViewportSize({ width: 1280, height: 900 });
  const results = [];
  for (const job of jobs) {
    await page.goto(job.url, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForTimeout(2500);
    const state = await page.evaluate(() => {
      const video = document.querySelector('video');
      if (!video) return null;
      video.muted = true;
      video.pause();
      const ratio = video.videoWidth / video.videoHeight;
      const width = Math.min(960, Math.floor(880 * ratio));
      const height = Math.round(width / ratio);
      Object.assign(video.style, { position: 'fixed', left: '0', top: '0', width: `${width}px`, height: `${height}px`,
        maxWidth: 'none', maxHeight: 'none', margin: '0' });
      return { duration: video.duration, width, height };
    });
    if (!state) { results.push({ name: job.name, error: 'no video' }); continue; }
    const end = Math.min(job.t1 ?? state.duration, state.duration - 0.05);
    let index = 0;
    for (let t = job.t0 || 0; t < end; t += 1 / job.fps) {
      await page.evaluate(async (at) => {
        const video = document.querySelector('video');
        await new Promise((resolve) => {
          const done = () => { video.removeEventListener('seeked', done); resolve(); };
          video.addEventListener('seeked', done);
          video.currentTime = at;
          setTimeout(done, 2500);
        });
        await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      }, t);
      await page.screenshot({ path: `${root}${job.name}/f${String(index).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 72,
        clip: { x: 0, y: 0, width: state.width, height: state.height }, timeout: 8000 });
      index += 1;
    }
    results.push({ name: job.name, frames: index, ...state });
  }
  return results;
}
