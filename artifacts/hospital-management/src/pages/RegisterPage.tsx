import { useState } from "react";
import { Link, useLocation } from "wouter";
import { useRegister } from "@workspace/api-client-react";
import { useAuth } from "@/contexts/AuthContext";
import { SnowCap } from "@/components/SnowCap";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Activity } from "lucide-react";

export default function RegisterPage() {
  const [, setLocation] = useLocation();
  const { login } = useAuth();
  const [form, setForm] = useState({
    firstName: "", lastName: "", username: "", email: "",
    password: "", phone: "", role: "PATIENT"
  });
  const [error, setError] = useState("");
  const registerMutation = useRegister();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const result = await registerMutation.mutateAsync({
        data: {
          username: form.username,
          email: form.email,
          password: form.password,
          role: form.role as any,
          phone: form.phone || null,
          firstName: form.firstName || null,
          lastName: form.lastName || null,
        }
      });
      login(result.accessToken, result.user);
      const redirectMap: Record<string, string> = {
        PATIENT: "/patient/dashboard",
        DOCTOR: "/doctor/dashboard",
        ADMIN: "/admin/dashboard",
      };
      setLocation(redirectMap[result.user.role] ?? "/");
    } catch (err: any) {
      setError(err?.data?.error ?? "Registration failed. Please try again.");
    }
  };

  const update = (field: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    setForm(f => ({ ...f, [field]: e.target.value }));

  return (
    <div className="min-h-screen bg-[#0e0e10] flex items-center justify-center p-6">
      <div className="w-full max-w-[440px] relative z-20 pt-6">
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
            <p className="text-neutral-400 mt-1 text-xs">Create your account to access smart healthcare</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="rounded-xl border border-rose-500/40 bg-rose-950/50 text-rose-200 text-xs px-4 py-3">
                {error}
              </div>
            )}

            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label className="text-neutral-300 text-xs">First Name</Label>
                <Input placeholder="John" value={form.firstName} onChange={update("firstName")} />
              </div>
              <div className="space-y-1.5">
                <Label className="text-neutral-300 text-xs">Last Name</Label>
                <Input placeholder="Doe" value={form.lastName} onChange={update("lastName")} />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label className="text-neutral-300 text-xs">Username <span className="text-rose-400">*</span></Label>
              <Input placeholder="johndoe" value={form.username} onChange={update("username")} required minLength={3} />
            </div>

            <div className="space-y-1.5">
              <Label className="text-neutral-300 text-xs">Email address <span className="text-rose-400">*</span></Label>
              <Input type="email" placeholder="you@example.com" value={form.email} onChange={update("email")} required />
            </div>

            <div className="space-y-1.5">
              <Label className="text-neutral-300 text-xs">Password <span className="text-rose-400">*</span></Label>
              <Input type="password" placeholder="At least 6 characters" value={form.password} onChange={update("password")} required minLength={6} />
            </div>

            <div className="space-y-1.5">
              <Label className="text-neutral-300 text-xs">Phone</Label>
              <Input type="tel" placeholder="+1 234 567 8900" value={form.phone} onChange={update("phone")} />
            </div>

            <div className="space-y-1.5">
              <Label className="text-neutral-300 text-xs">I am registering as <span className="text-rose-400">*</span></Label>
              <select
                value={form.role}
                onChange={update("role")}
                className="tf-input w-full px-3 py-2.5 rounded-lg text-sm"
              >
                <option value="PATIENT">Patient</option>
                <option value="DOCTOR">Doctor</option>
                <option value="ADMIN">Administrator</option>
              </select>
            </div>

            <Button
              type="submit"
              className="w-full rounded-lg bg-white text-neutral-950 font-semibold hover:bg-neutral-200"
              disabled={registerMutation.isPending}
            >
              {registerMutation.isPending ? "Creating account..." : "Create Account"}
            </Button>
          </form>

          <div className="mt-6 pt-5 border-t border-white/10">
            <p className="text-xs text-center text-neutral-400">
              Already have an account?{" "}
              <Link href="/login" className="text-neutral-200 font-medium hover:text-white hover:underline">Sign in</Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
