<?php
function mlari_panel_red(): void {
    ?>
    <section id="mlari" class="mlari-panel-red" aria-label="Panel de red MLARI">
      <div class="mlari-header"><div><span class="eyebrow">MLARI · CABLE MILENIO S.A.C.</span><h2>Topología interactiva del laboratorio</h2><p style="margin:2px 0;color:var(--muted);font-size:12px">Datos en vivo de Cacti (arrastra, haz zoom y filtra los nodos)</p></div><div class="header-status"><span id="refresh-status">Cargando datos…</span> <button id="refresh-button" type="button">Actualizar</button></div></div>
      <div id="mlari-error" class="error" hidden></div><div id="mlari-content"></div>
      <aside id="mlari-drawer" class="drawer" hidden><button id="drawer-close" type="button" aria-label="Cerrar detalle">×</button><div id="drawer-content"></div></aside>
    </section>
    <script defer src="assets/mlari.js?v=9"></script>
    <?php
}
