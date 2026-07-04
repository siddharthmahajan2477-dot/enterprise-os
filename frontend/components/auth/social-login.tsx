"use client";

import { Button } from "@/components/ui/button";
import { socialLogin as socialLoginApi } from "@/lib/api";

export function SocialLogin({
  onSuccess,
  onError,
  setLoading
}: {
  onSuccess: (session: any, provider: string) => void;
  onError: (message: string) => void;
  setLoading: (loading: boolean) => void;
}) {
  const handleSocialLogin = async (provider: string) => {
    setLoading(true);
    try {
      const mockEmail = `sso.${provider}.${Math.floor(Math.random() * 10000)}@technova.example`;
      const mockName = `${provider.charAt(0).toUpperCase() + provider.slice(1)} SSO User`;
      const session = await socialLoginApi({
        provider,
        email: mockEmail,
        full_name: mockName
      });
      onSuccess(session, provider);
    } catch (error) {
      onError(error instanceof Error ? error.message : `SSO failed for ${provider}.`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid grid-cols-3 gap-2">
      <Button onClick={() => handleSocialLogin("google")} variant="outline" className="w-full flex items-center justify-center gap-1 border-slate-200">
        <span className="font-extrabold text-blue-600">G</span>oogle
      </Button>
      <Button onClick={() => handleSocialLogin("github")} variant="outline" className="w-full flex items-center justify-center gap-1 border-slate-200">
        <span className="font-extrabold text-slate-900">Git</span>Hub
      </Button>
      <Button onClick={() => handleSocialLogin("linkedin")} variant="outline" className="w-full flex items-center justify-center gap-1 border-slate-200">
        <span className="font-extrabold text-blue-800">In</span>kedIn
      </Button>
    </div>
  );
}
