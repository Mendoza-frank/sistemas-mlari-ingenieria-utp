/* Mini gráfico de líneas en SVG puro, sin dependencias externas.
 * Pensado para series cortas (decenas de puntos), no para reemplazar RRDtool. */
(() => {
  'use strict';

  function mlariLineChart(svg, series, opts) {
    opts = opts || {};
    const color = opts.color || '#09c8e8';
    const w = 640, h = 180, pad = 28;
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
    svg.innerHTML = '';
    const ns = 'http://www.w3.org/2000/svg';
    const puntos = series.filter(v => typeof v === 'number' && !Number.isNaN(v));
    if (puntos.length < 2) {
      const txt = document.createElementNS(ns, 'text');
      txt.setAttribute('x', w / 2); txt.setAttribute('y', h / 2);
      txt.setAttribute('text-anchor', 'middle'); txt.setAttribute('fill', '#4a6d89');
      txt.setAttribute('font-size', '13'); txt.textContent = 'Sin suficientes datos todavía';
      svg.append(txt);
      return;
    }
    const max = Math.max(...puntos), min = Math.min(...puntos);
    const rango = max - min || 1;
    const n = series.length;
    const x = i => pad + (i / (n - 1)) * (w - pad * 2);
    const y = v => h - pad - ((v - min) / rango) * (h - pad * 2);

    for (const frac of [0, 0.5, 1]) {
      const ly = pad + frac * (h - pad * 2);
      const line = document.createElementNS(ns, 'line');
      line.setAttribute('x1', pad); line.setAttribute('x2', w - pad);
      line.setAttribute('y1', ly); line.setAttribute('y2', ly);
      line.setAttribute('stroke', '#dbe9f2'); line.setAttribute('stroke-width', '1');
      svg.append(line);
    }

    let d = '';
    series.forEach((v, i) => {
      if (typeof v !== 'number' || Number.isNaN(v)) return;
      d += (d === '' ? 'M' : 'L') + x(i).toFixed(1) + ',' + y(v).toFixed(1) + ' ';
    });
    const path = document.createElementNS(ns, 'path');
    path.setAttribute('d', d.trim());
    path.setAttribute('fill', 'none');
    path.setAttribute('stroke', color);
    path.setAttribute('stroke-width', '2.2');
    path.setAttribute('stroke-linejoin', 'round');
    svg.append(path);

    series.forEach((v, i) => {
      if (typeof v !== 'number' || Number.isNaN(v)) return;
      const c = document.createElementNS(ns, 'circle');
      c.setAttribute('cx', x(i)); c.setAttribute('cy', y(v)); c.setAttribute('r', '2.5');
      c.setAttribute('fill', color);
      svg.append(c);
    });

    [[max, 'max'], [min, 'min']].forEach(([valor, etiqueta]) => {
      const txt = document.createElementNS(ns, 'text');
      txt.setAttribute('x', 4); txt.setAttribute('y', y(valor) + (etiqueta === 'max' ? -4 : 12));
      txt.setAttribute('font-size', '10'); txt.setAttribute('fill', '#4a6d89');
      txt.textContent = Math.round(valor * 100) / 100;
      svg.append(txt);
    });
  }

  window.mlariLineChart = mlariLineChart;
})();
