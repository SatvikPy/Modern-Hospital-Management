import { createContext, useContext, useState, useEffect, type ReactNode } from "react";

interface ThemeEffectsContextType {
  snowEnabled: boolean;
  toggleSnow: () => void;
}

const ThemeEffectsContext = createContext<ThemeEffectsContextType | undefined>(undefined);

export function ThemeEffectsProvider({ children }: { children: ReactNode }) {
  const [snowEnabled, setSnowEnabled] = useState<boolean>(() => {
    const saved = localStorage.getItem("hms_snow_enabled");
    return saved === null ? true : saved === "true";
  });

  useEffect(() => {
    document.documentElement.classList.add("dark");
  }, []);

  const toggleSnow = () => {
    setSnowEnabled((prev) => {
      const next = !prev;
      localStorage.setItem("hms_snow_enabled", String(next));
      return next;
    });
  };

  return (
    <ThemeEffectsContext.Provider value={{ snowEnabled, toggleSnow }}>
      {children}
    </ThemeEffectsContext.Provider>
  );
}

export function useThemeEffects() {
  const ctx = useContext(ThemeEffectsContext);
  if (!ctx) {
    throw new Error("useThemeEffects must be used within ThemeEffectsProvider");
  }
  return ctx;
}
