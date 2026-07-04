"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Mail, KeyRound } from "lucide-react";
import { forgotPassword as forgotPasswordApi, resetPassword as resetPasswordApi } from "@/lib/api";

export function ForgotPassword({
  onStatusChange,
  setLoading
}: {
  onStatusChange: (type: "idle" | "loading" | "success" | "error", message: string) => void;
  setLoading: (loading: boolean) => void;
}) {
  const [resetEmail, setResetEmail] = useState("");
  const [resetCode, setResetCode] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [resetSent, setResetSent] = useState(false);

  const handleForgotPassword = async () => {
    setLoading(true);
    onStatusChange("loading", "Generating reset code...");
    try {
      const res = await forgotPasswordApi({ email: resetEmail });
      setResetSent(true);
      onStatusChange("idle", res.message);
    } catch (error) {
      onStatusChange("error", error instanceof Error ? error.message : "Failed to generate password reset request.");
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async () => {
    setLoading(true);
    onStatusChange("loading", "Updating password...");
    try {
      const res = await resetPasswordApi({ email: resetEmail, token: resetCode, password: newPassword });
      onStatusChange("success", res.message + " Please log in with your new password.");
      setResetSent(false);
      setResetEmail("");
      setResetCode("");
      setNewPassword("");
    } catch (error) {
      onStatusChange("error", error instanceof Error ? error.message : "Password reset failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      {!resetSent ? (
        <>
          <p className="text-xs text-muted-foreground">Enter your work email address, and we'll generate a mock password reset code for you.</p>
          <Input value={resetEmail} onChange={(e) => setResetEmail(e.target.value)} placeholder="email@company.com" />
          <Button onClick={handleForgotPassword} className="w-full">
            <Mail className="h-4 w-4" /> Send reset code
          </Button>
        </>
      ) : (
        <>
          <p className="text-xs text-emerald-700 font-semibold">Reset code sent! Paste the code shown in the backend console output to set your new password.</p>
          <Input value={resetEmail} disabled placeholder="email@company.com" />
          <Input value={resetCode} onChange={(e) => setResetCode(e.target.value)} placeholder="Reset Code (e.g. A1B2C3D4)" />
          <Input value={newPassword} onChange={(e) => setNewPassword(e.target.value)} type="password" placeholder="New Password" />
          <Button onClick={handleResetPassword} className="w-full">
            <KeyRound className="h-4 w-4" /> Reset Password
          </Button>
          <Button onClick={() => setResetSent(false)} variant="outline" className="w-full">Cancel</Button>
        </>
      )}
    </div>
  );
}
