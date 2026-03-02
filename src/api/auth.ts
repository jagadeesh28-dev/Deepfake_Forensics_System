export const getAuthHeaders = (token: string | null) => {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  return headers;
};

export const apiFetch = async (url: string, options: RequestInit = {}, token: string | null = null) => {
  const headers: Record<string, string> = getAuthHeaders(token);

  if (options.headers && typeof options.headers === 'object') {
    Object.assign(headers, options.headers);
  }

  const res = await fetch(`http://localhost:8000${url}`, {
    ...options,
    headers,
  });

  if (res.status === 401) {
    // Handle logout - redirect to appropriate login
    const path = window.location.pathname;
    if (path.startsWith("/admin")) {
      window.location.href = "/admin/login";
    } else if (path.startsWith("/reviewer")) {
      window.location.href = "/reviewer/login";
    } else {
      window.location.href = "/admin/login";
    }
    throw new Error("Unauthorized");
  }

  return res;
};