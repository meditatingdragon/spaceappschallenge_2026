<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    isActive: boolean;
    mode?: "listening" | "speaking" | "idle";
  }>(),
  {
    mode: "idle"
  }
);
</script>

<template>
  <div class="flex items-center justify-center gap-1.5 h-12 w-full px-4">
    <div
      v-for="i in 12"
      :key="i"
      class="w-1 rounded-full transition-all duration-150"
      :class="[
        mode === 'listening'
          ? 'bg-gradient-to-t from-cyan-500 to-blue-400'
          : mode === 'speaking'
          ? 'bg-gradient-to-t from-emerald-500 to-teal-300'
          : 'bg-gray-700 h-2',
        isActive ? 'animate-pulse' : 'h-2'
      ]"
      :style="{
        height: isActive
          ? `${Math.max(8, Math.sin(i * 0.8 + Date.now() / 200) * 28 + 14)}px`
          : '6px',
        animationDelay: `${i * 75}ms`
      }"
    />
  </div>
</template>
