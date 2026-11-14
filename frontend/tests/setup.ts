import {
  ref,
  computed,
  reactive,
  watch,
  nextTick,
  onMounted,
  onUnmounted
} from "vue";
import { vi } from "vitest";

// Register Vue auto-imports globally for unit tests
(globalThis as any).ref = ref;
(globalThis as any).computed = computed;
(globalThis as any).reactive = reactive;
(globalThis as any).watch = watch;
(globalThis as any).nextTick = nextTick;
(globalThis as any).onMounted = onMounted;
(globalThis as any).onUnmounted = onUnmounted;

const states: Record<string, any> = {};
(globalThis as any).useState = (key: string, init?: () => any) => {
  if (!states[key]) {
    states[key] = ref(init ? init() : undefined);
  }
  return states[key];
};

// Nuxt composables auto-import stubs
(globalThis as any).useRouter = () => ({
  push: vi.fn(),
  replace: vi.fn()
});

(globalThis as any).useRoute = () => ({
  path: "/dashboard",
  params: {},
  query: {}
});

(globalThis as any).useRuntimeConfig = () => ({
  apiInternalUrl: "http://backend:8000",
  public: {
    apiBaseUrl: "http://localhost:8000"
  }
});

(globalThis as any).useApiClient = () => ({
  fetchApi: vi.fn().mockResolvedValue([]),
  baseURL: "http://localhost:8000"
});
