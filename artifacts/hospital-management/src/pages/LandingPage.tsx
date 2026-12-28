import { Link } from "wouter";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { SnowCap } from "@/components/SnowCap";
import { useListDoctors } from "@workspace/api-client-react";
import { useThemeEffects } from "@/contexts/ThemeEffectsContext";
import {
  Activity, Shield, Brain, Calendar, FileText, Users, Star,
  ArrowRight, HeartPulse, Microscope, Stethoscope, Snowflake,
} from "lucide-react";

const SPECIALIZATIONS = [
  "Cardiologist", "Neurologist", "Pulmonologist", "Endocrinologist",
  "Gastroenterologist", "Orthopedic", "Dermatologist", "Ophthalmologist",
];

const STATS = [
  { label: "Patients Served", value: "50,000+", icon: Users, color: "text-sky-400" },
  { label: "Specialist Doctors", value: "200+", icon: Stethoscope, color: "text-emerald-400" },
  { label: "Years of Excellence", value: "25+", icon: Star, color: "text-amber-400" },
  { label: "Departments", value: "40+", icon: HeartPulse, color: "text-rose-400" },
];

const SERVICES = [
  { title: "AI Disease Prediction", desc: "Enter your symptoms and get an instant ML-powered disease prediction with specialist recommendations.", icon: Brain, color: "text-sky-400" },
  { title: "Online Appointments", desc: "Book appointments with specialists from the comfort of your home, available 24/7.", icon: Calendar, color: "text-emerald-400" },
  { title: "Digital Health Records", desc: "Access your complete medical history, prescriptions, and reports securely online.", icon: FileText, color: "text-amber-400" },
  { title: "AI Medical Chatbot", desc: "Get instant answers to your health questions from our intelligent medical assistant.", icon: Activity, color: "text-sky-400" },
  { title: "Expert Specialists", desc: "Access a network of board-certified specialists across all major medical disciplines.", icon: Stethoscope, color: "text-emerald-400" },
  { title: "Lab & Reports", desc: "Upload and analyze your medical reports with AI-powered insights and abnormality detection.", icon: Microscope, color: "text-amber-400" },
];

export default function LandingPage() {
  const { data: doctorsData } = useListDoctors({ limit: 8 });
  const { snowEnabled, toggleSnow } = useThemeEffects();

  return (
    <div className="relative min-h-screen bg-[#0e0e10] text-neutral-100">
      {/* Nav */}
      <nav className="sticky top-0 z-30 border-b border-white/10 bg-[#141417]/90 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 py-3.5 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5 font-bold tracking-tight text-white">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-amber-400 to-orange-500 text-neutral-950 flex items-center justify-center shadow-sm">
              <Activity className="w-4 h-4 stroke-[2.5]" />
            </div>
            <span>Modern Hospital Management</span>
          </Link>
          <div className="flex items-center gap-2 sm:gap-3">
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={toggleSnow}
              className={`hidden sm:inline-flex gap-1.5 text-xs border border-white/10 ${snowEnabled ? "text-sky-300 bg-white/5" : "text-neutral-400"}`}
            >
              <Snowflake className="w-3.5 h-3.5" />
              Snow {snowEnabled ? "On" : "Off"}
            </Button>
            <Link href="/login">
              <Button variant="ghost" size="sm" className="text-neutral-300 hover:bg-white/5 hover:text-white">
                Sign In
              </Button>
            </Link>
            <Link href="/register">
              <Button size="sm" className="bg-white text-neutral-950 font-semibold hover:bg-neutral-200">
                Get Started
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative z-20 pt-10 pb-12 px-6">
        <div className="max-w-7xl mx-auto space-y-10">
          <div className="relative rounded-3xl border border-white/10 bg-gradient-to-br from-[#1b1b1f] via-[#151518] to-[#231f1b] p-8 shadow-2xl shadow-black/60 sm:p-14">
            <SnowCap maxDepth={14} cornerInset={22} />
            <div className="max-w-3xl space-y-6">
              <div className="inline-flex items-center gap-2 rounded-full border border-amber-400/30 bg-amber-400/10 px-3 py-1 text-xs font-medium text-amber-300">
                <Shield className="w-3.5 h-3.5" />
                AI-Powered Healthcare Platform
              </div>
              <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-white leading-tight">
                Modern Hospital Management with{" "}
                <span className="text-amber-300">Intelligent Care</span>
              </h1>
              <p className="text-base sm:text-lg text-neutral-300 leading-relaxed">
                A comprehensive healthcare platform connecting patients, doctors, and administrators with ML-powered disease prediction, smart appointments, and complete medical record management.
              </p>
              <div className="flex flex-wrap gap-3 pt-2">
                <Link href="/register">
                  <Button size="lg" className="gap-2 rounded-xl bg-white text-neutral-950 font-semibold hover:bg-neutral-200">
                    Register as Patient
                    <ArrowRight className="w-4 h-4" />
                  </Button>
                </Link>
                <Link href="/login">
                  <Button variant="outline" size="lg" className="rounded-xl border-white/15 bg-[#26262b] text-neutral-100 hover:bg-[#303036]">
                    Sign In to Dashboard
                  </Button>
                </Link>
              </div>
            </div>
          </div>

          {/* Stat cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-5 pt-2">
            {STATS.map((stat) => (
              <Card key={stat.label} className="border-white/10 bg-[#1c1c20] shadow-xl">
                <SnowCap maxDepth={9} cornerInset={14} />
                <CardContent className="p-5 flex items-center gap-3.5">
                  <div className="w-10 h-10 rounded-xl bg-[#26262b] border border-white/10 flex items-center justify-center flex-shrink-0">
                    <stat.icon className={`w-5 h-5 ${stat.color}`} />
                  </div>
                  <div>
                    <p className="text-xl font-bold text-white">{stat.value}</p>
                    <p className="text-xs text-neutral-400">{stat.label}</p>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Services */}
      <section className="relative z-20 py-14 px-6">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-white mb-3">Complete Healthcare Services</h2>
            <p className="text-neutral-400 max-w-2xl mx-auto">
              Everything you need for modern healthcare management, powered by machine learning and clinical insights.
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6 pt-2">
            {SERVICES.map((s) => (
              <Card key={s.title} className="border-white/10 bg-[#1c1c20] shadow-xl hover:border-white/20 transition-all">
                <SnowCap maxDepth={11} cornerInset={16} />
                <CardContent className="p-6">
                  <s.icon className={`w-7 h-7 ${s.color} mb-4`} />
                  <h3 className="font-semibold text-white text-lg mb-2">{s.title}</h3>
                  <p className="text-sm text-neutral-400 leading-relaxed">{s.desc}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Doctors */}
      {Array.isArray(doctorsData?.data) && doctorsData.data.length > 0 && (
        <section className="relative z-20 py-14 px-6">
          <div className="max-w-7xl mx-auto">
            <div className="text-center mb-12">
              <h2 className="text-3xl font-bold text-white mb-3">Our Specialist Doctors</h2>
              <p className="text-neutral-400">Board-certified specialists dedicated to your health</p>
            </div>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 pt-2">
              {doctorsData.data.slice(0, 8).map((doctor) => (
                <Card key={doctor.id} className="border-white/10 bg-[#1c1c20] shadow-xl hover:border-white/20 transition-all text-center">
                  <SnowCap maxDepth={10} cornerInset={14} />
                  <CardContent className="p-6">
                    <div className="w-14 h-14 rounded-full bg-[#26262b] border border-white/10 flex items-center justify-center mx-auto mb-4">
                      <span className="text-xl font-bold text-amber-300">
                        {(doctor.user?.firstName || doctor.user?.username || "D").charAt(0).toUpperCase()}
                      </span>
                    </div>
                    <h3 className="font-semibold text-white text-sm mb-1">
                      Dr. {doctor.user?.firstName && doctor.user?.lastName
                        ? `${doctor.user.firstName} ${doctor.user.lastName}`
                        : doctor.user?.username}
                    </h3>
                    <p className="text-xs text-sky-400 font-medium mb-2">{doctor.specialization}</p>
                    {doctor.experience && (
                      <p className="text-xs text-neutral-400">{doctor.experience} years experience</p>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Specializations */}
      <section className="relative z-20 py-12 px-6">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-white mb-3">Medical Specializations</h2>
            <p className="text-neutral-400">Expert care across all major medical disciplines</p>
          </div>
          <div className="flex flex-wrap gap-3 justify-center">
            {SPECIALIZATIONS.map((spec) => (
              <span key={spec} className="px-4 py-2 bg-[#1c1c20] text-neutral-200 border border-white/10 rounded-full text-sm font-medium">
                {spec}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="relative z-20 py-12 px-6">
        <div className="max-w-5xl mx-auto relative rounded-3xl border border-white/10 bg-gradient-to-br from-[#1b1b1f] via-[#151518] to-[#231f1b] p-10 sm:p-14 text-center shadow-2xl shadow-black/60">
          <SnowCap maxDepth={12} cornerInset={20} />
          <h2 className="text-3xl font-bold text-white mb-4">Ready to Experience Smarter Healthcare?</h2>
          <p className="text-neutral-300 mb-8 max-w-xl mx-auto">
            Join thousands of patients who trust Modern Hospital Management for their healthcare.
          </p>
          <div className="flex flex-wrap gap-3 justify-center">
            <Link href="/register">
              <Button size="lg" className="gap-2 rounded-xl bg-white text-neutral-950 font-semibold hover:bg-neutral-200">
                Create Free Account
                <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
            <Link href="/login">
              <Button variant="outline" size="lg" className="rounded-xl border-white/15 bg-[#26262b] text-neutral-100 hover:bg-[#303036]">
                Sign In
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-20 border-t border-white/10 py-8 px-6 mt-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-amber-400 to-orange-500 text-neutral-950 flex items-center justify-center">
              <Activity className="w-4 h-4 stroke-[2.5]" />
            </div>
            <span className="font-bold text-white">Modern Hospital Management</span>
          </div>
          <p className="text-sm text-neutral-500">
            AI-Powered Hospital Management System — Providing quality healthcare management
          </p>
        </div>
      </footer>
    </div>
  );
}
