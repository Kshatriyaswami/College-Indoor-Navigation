import { useNavigate } from "react-router-dom";
import { Navigation as NavIcon, Map as MapIcon, Compass, ExternalLink } from "lucide-react";
import ChatNavigator from "@/components/ChatNavigator";
import { ThemeToggle } from "@/components/ThemeToggle";
import { LanguageSwitcher } from "@/components/LanguageSwitcher";
import { useLanguage } from "@/context/LanguageContext";

const Home = () => {
  const navigate = useNavigate();
  const { t } = useLanguage();

  const handleStartNavigation = (destinationId: string, startId: string) => {
    navigate(`/navigate?to=${destinationId}&from=${startId}`);
  };

  return (
    <div className="h-[100dvh] bg-background flex flex-col lg:flex-row overflow-hidden support-dvh relative transition-colors duration-500">

      {/* LEFT PANEL (Chat & Interaction) - Full Height */}
      <div className="flex-1 flex flex-col h-full relative z-20 border-r border-border/50 bg-background/80 backdrop-blur-sm lg:max-w-[450px] xl:max-w-[500px]">
        {/* Header */}
        <header className="py-4 px-6 shrink-0 md:py-6 flex items-center justify-between z-20 border-b border-border/40">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-primary/10 backdrop-blur-md border border-primary/20 shadow-glow">
              <NavIcon className="h-5 w-5 text-primary" />
            </div>
            <h1 className="text-lg font-bold text-foreground tracking-tight md:text-xl font-mono">{t("title")}</h1>
          </div>
          <div className="flex items-center gap-2">
            <a href="https://snjb.org/tour/" target="_blank" rel="noopener noreferrer" className="p-2 rounded-xl bg-secondary/50 hover:bg-secondary text-foreground transition-all flex items-center gap-2" title={t("virtual_tour")}>
              <ExternalLink className="h-4 w-4" />
              <span className="text-xs font-semibold hidden md:inline">{t("virtual_tour")}</span>
            </a>
            <LanguageSwitcher />
            <ThemeToggle />
          </div>
        </header>

        {/* Main Chat Area */}
        <main className="flex-1 w-full flex flex-col overflow-hidden relative">
          {/* Remove padding/margin constraints to make it full panel */}
          <ChatNavigator onStartNavigation={handleStartNavigation} />
        </main>
      </div>

      {/* RIGHT PANEL (Visual Showcase) - Hidden on Mobile, Visible on Desktop */}
      <div className="hidden lg:flex flex-1 flex-col relative overflow-hidden bg-map-background">

        {/* Decorative Grid/Graph Background */}
        <div className="absolute inset-0 w-full h-full opacity-[0.03] pointer-events-none"
          style={{
            backgroundImage: 'linear-gradient(currentColor 1px, transparent 1px), linear-gradient(90deg, currentColor 1px, transparent 1px)',
            backgroundSize: '40px 40px'
          }}
        />

        {/* Center Visual Content */}
        <div className="flex-1 flex flex-col items-center justify-center p-12 text-center relative z-10">
          <div className="mb-8 relative group">
            <div className="absolute inset-0 bg-primary/20 blur-[60px] rounded-full group-hover:bg-primary/30 transition-all duration-700" />
            <div className="relative w-64 h-64 rounded-3xl border border-primary/20 bg-card/10 backdrop-blur-md shadow-2xl flex items-center justify-center rotate-3 hover:rotate-0 transition-all duration-500">
              <Compass className="w-32 h-32 text-primary drop-shadow-[0_0_15px_rgba(59,130,246,0.5)]" strokeWidth={1} />
            </div>
            {/* Floating Elements */}
            <div className="absolute -top-6 -right-6 p-4 rounded-2xl bg-card border border-border shadow-lg animate-bounce [animation-duration:3s]">
              <MapIcon className="w-8 h-8 text-secondary-foreground" />
            </div>
            <div className="absolute -bottom-4 -left-8 p-3 rounded-xl bg-primary text-primary-foreground shadow-lg animate-pulse [animation-duration:4s]">
              <NavIcon className="w-6 h-6" />
            </div>
          </div>

          <h2 className="text-4xl font-bold font-mono tracking-tight text-foreground mb-4 max-w-lg">
            Next-Gen Indoor Navigation
          </h2>
          <p className="text-muted-foreground text-lg max-w-md leading-relaxed">
            Find your way around SNJB College with real-time pathfinding, room locator, and detailed floor maps.
          </p>

          <div className="mt-12 flex items-center gap-2 text-sm text-primary/70 font-mono border px-4 py-2 rounded-full border-primary/20 bg-primary/5">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-primary"></span>
            </span>
            System Operational • v2.0
          </div>
        </div>

        {/* Bottom fade */}
        <div className="absolute bottom-0 left-0 w-full h-32 bg-gradient-to-t from-background to-transparent pointer-events-none" />
      </div>

      {/* Background Decor - Dynamic Glow (Global) */}
      <div className="fixed top-[-20%] left-[-20%] w-[50%] h-[50%] bg-primary/10 rounded-full blur-[120px] pointer-events-none -z-10 animate-pulse-slow" />
    </div>
  );
};

export default Home;
