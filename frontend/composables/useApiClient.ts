export const useApiClient = () => {
  const config = useRuntimeConfig();

  // In SSR (e.g. Docker network), resolve internal docker hostname http://backend:8000
  // On client browser, resolve public endpoint http://localhost:8000
  const baseURL = import.meta.server
    ? config.apiInternalUrl || "http://backend:8000"
    : config.public.apiBaseUrl || "http://localhost:8000";

  const fetchApi = async <T>(endpoint: string, options: any = {}): Promise<T> => {
    try {
      return await $fetch<T>(endpoint, {
        baseURL,
        ...options,
        headers: {
          "Content-Type": "application/json",
          ...options.headers
        }
      });
    } catch (err: any) {
      // Extract RFC 7807 problem details or detail string if available
      const detail = err?.data?.detail || err?.data?.message || err?.message || "An unexpected error occurred";
      const customErr = new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
      (customErr as any).status = err?.status || err?.statusCode;
      (customErr as any).data = err?.data;
      throw customErr;
    }
  };

  return { fetchApi, baseURL };
};
