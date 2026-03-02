"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

export function useAdminGuard() {
  const router = useRouter();
  const [isAuthorized, setIsAuthorized] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Read auth state from localStorage
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");

    // Validate auth + role
    if (!token || role !== "admin") {
      // Don't render - redirect using router.replace
      router.replace("/admin/login");
      setIsLoading(false);
      return;
    }

    // Auth is valid
    setIsAuthorized(true);
    setIsLoading(false);
  }, [router]);

  return { isAuthorized, isLoading };
}
