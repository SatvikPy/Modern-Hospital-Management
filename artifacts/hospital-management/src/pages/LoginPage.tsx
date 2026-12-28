import { useState } from "react";
import { Link, useLocation } from "wouter";
import { useLogin } from "@workspace/api-client-react";
import { useAuth } from "@/contexts/AuthContext";
import { SnowCap } from "@/components/SnowCap";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Activity, Eye, EyeOff } from "lucide-react";

export default function LoginPage() {
  const [, setLocation] = useLocation();
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const loginMutation = useLogin();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const result = await loginMutation.mutateAsync({ data: { email, password } });
      login(result.accessToken, result.user);
      const redirectMap: Record<string, string> = {
        PATIENT: "/patient/dashboard",
        DOCTOR: "/doctor/dashboard",
        ADMIN: "/admin/dashboard",
      };
      setLocation(redirectMap[result.user.role] ?? "/");
    } catch (err: any) {
      setError(err?.data?.error ?? "Invalid email or password");
    }
  };

  return (
    <div className="min-h-screen bg-[#0e0e10] flex items-center justify-center p-6">
      <div className="w-full max-w-[420px] relative z-20 pt-6">
        <div className="relative rounded-2xl border border-white/10 bg-[#222225] p-8 shadow-2xl shadow-black/70">
          <SnowCap maxDepth={14} cornerInset={16} />

          <div className="flex flex-col items-center text-center mb-6">
            <Link href="/" className="inline-flex flex-col items-center gap-3">
              <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-amber-400 to-orange-500 text-neutral-950 flex items-center justify-center shadow-md">
                <Activity className="w-6 h-6 stroke-[2.5]" />
              </div>
              <span className="text-xl font-semibold tracking-tight text-white">
                Modern Hospital Management
              </span>
            </Link>
            <p className="text-neutral-400 mt-1 text-xs">Sign in to your account to continue</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="rounded-xl border border-rose-500/40 bg-rose-950/50 text-rose-200 text-xs px-4 py-3">
                {error}
              </div>
            )}
            <div className="space-y-1.5">
              <Label htmlFor="email" className="text-neutral-300 text-xs">Email address</Label>
              <Input
                id="email"
                type="email"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="email"
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="password" className="text-neutral-300 text-xs">Password</Label>
              <div className="relative">
                <Input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  autoComplete="current-password"
                  className="pr-10"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-400 hover:text-white"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>
            <Button
              type="submit"
              className="w-full rounded-lg bg-white text-neutral-950 font-semibold hover:bg-neutral-200"
              disabled={loginMutation.isPending}
            >
              {loginMutation.isPending ? "Signing in..." : "Sign In"}
            </Button>
          </form>

          <div className="mt-6 flex items-center justify-between text-xs text-neutral-400">
            <Link href="/" className="hover:text-white">Back to Home</Link>
            <Link href="/register" className="font-medium text-neutral-200 hover:text-white">
              Create account
            </Link>
          </div>

          <div className="mt-5 p-3.5 rounded-xl border border-white/10 bg-[#141417]">
            <p className="text-xs text-neutral-300 font-medium mb-1.5">Demo accounts:</p>
            <div className="space-y-1 text-xs text-neutral-400">
              <p>Patient: patient@demo.com / password123</p>
              <p>Doctor: doctor@demo.com / password123</p>
              <p>Admin: admin@demo.com / password123</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
