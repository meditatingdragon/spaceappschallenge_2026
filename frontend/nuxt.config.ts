// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: "2024-11-01",
  devtools: { enabled: false },
  modules: [
    "@nuxtjs/tailwindcss",
    "@pinia/nuxt"
  ],
  runtimeConfig: {
    apiInternalUrl: process.env.NUXT_API_INTERNAL_URL || "http://backend:8000",
    public: {
      apiBaseUrl: process.env.NUXT_PUBLIC_API_BASE_URL || "http://localhost:8000"
    }
  },
  app: {
    head: {
      title: "Crew Mission Health Monitoring | NASA Space Apps",
      meta: [
        { charset: "utf-8" },
        { name: "viewport", content: "width=device-width, initial-scale=1" },
        { name: "description", content: "Astronaut Health & Mission Readiness AI Assistant" }
      ],
      link: [
        { rel: "icon", type: "image/x-icon", href: "/favicon.ico" }
      ]
    }
  },
  css: ["~/assets/css/main.css"]
});
