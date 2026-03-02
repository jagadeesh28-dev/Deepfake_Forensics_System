"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "../../../src/auth/AuthContext";

export function useReviewerGuard() {
  const router = useRouter();
  const { token, user } = useAuth();
  const [isAuthorized, setIsAuthorized] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Wait for auth context to load
    if (!token || !user) {
      setIsLoading(true);
      return;
    }

    // Validate role
    if (user.role !== "reviewer") {
      // Redirect to login
      router.replace("/reviewer/login");
      setIsLoading(false);
      return;
    }

    // Auth is valid
    setIsAuthorized(true);
    setIsLoading(false);
  }, [router, token, user]);

  return { isAuthorized, isLoading };
}
