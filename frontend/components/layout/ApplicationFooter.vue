<script setup lang="ts">
// ApplicationFooter: Global footer displaying SI tools attribution & system status
</script>

<template>
  <footer
    data-testid="application-footer"
    class="border-t border-space-border bg-space-surface/90 backdrop-blur px-4 py-2 flex flex-col sm:flex-row items-center justify-between gap-1 text-[11px] font-mono text-gray-400 shrink-0 z-30"
  >
    <div class="flex items-center gap-2">
      <span class="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" />
      <span class="text-gray-300 font-semibold tracking-wider">A.S.T.R.A.</span>
      <span class="text-gray-600 hidden sm:inline">•</span>
      <span class="text-gray-500 hidden sm:inline">NASA Space Apps Challenge 2026</span>
    </div>

    <div class="text-gray-400 text-center sm:text-right">
      This application was built with SI tools (Google Antigravity).
    </div>
  </footer>
</template>
