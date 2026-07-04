"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { KeyRound } from "lucide-react";
import { login as loginToApi } from "@/lib/api";
import { SocialLogin } from "./social-login";

export function LoginPage({
  onLoginSuccess,
  onSocialLoginSuccess,
  onStatusChange,
  loading,
  setLoading
}: {
  onLoginSuccess: (session: any) => void;
  onSocialLoginSuccess: (session: any, provider: string) => void;
  onStatusChange: (type: "idle" | "loading" | "success" | "error", message: string) => void;
  loading: boolean;
  setLoading: (loading: boolean) => void;
}) {
  const [email, setEmail] = useState("maya@greengalaxy.example");
  const [password, setPassword] = useState("demo");
  const [rememberMe, setRememberMe] = useState(false);

  const handleLogin = async () => {
    setLoading(true);
    onStatusChange("loading", "Contacting FastAPI auth service...");
    try {
      const session = await loginToApi({ email, password });
      if (rememberMe) {
        window.localStorage.setItem("enterprise_os_remember_me", "true");
      } else {
        window.localStorage.removeItem("enterprise_os_remember_me");
      }
      onLoginSuccess(session);
    } catch (error) {
      onStatusChange("error", error instanceof Error ? error.message : "Unable to reach the backend auth API.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <Input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="maya@greengalaxy.example" />
      <Input value={password} onChange={(event) => setPassword(event.target.value)} type="password" placeholder="Password" />
      
      <div className="flex items-center space-x-2">
        <input
          type="checkbox"
          id="rememberMe"
          checked={rememberMe}
          onChange={(e) => setRememberMe(e.target.checked)}
          className="h-4 w-4 rounded border-slate-300 bg-white text-blue-600 focus:ring-blue-500"
        />
        <label htmlFor="rememberMe" className="text-sm font-semibold text-slate-700 select-none">
          Remember Me
        </label>
      </div>

      <Button onClick={handleLogin} disabled={loading} className="w-full">
        <KeyRound className="h-4 w-4" /> {loading ? "Signing in..." : "Sign in"}
      </Button>

      <div className="relative flex py-2 items-center">
        <div className="flex-grow border-t border-slate-200"></div>
        <span className="flex-shrink mx-4 text-slate-400 text-xs font-bold uppercase tracking-wider">Or continue with</span>
        <div className="flex-grow border-t border-slate-200"></div>
      </div>

      <SocialLogin
        onSuccess={onSocialLoginSuccess}
        onError={(msg) => onStatusChange("error", msg)}
        setLoading={setLoading}
      />
    </div>
  );
}
