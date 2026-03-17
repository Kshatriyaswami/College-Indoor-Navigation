import { useState, useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { ArrowLeft, Volume2, MapPin, CheckCircle2, AlertCircle, User, ExternalLink, X } from "lucide-react";
import { useToast } from "@/hooks/use-toast";
import { ThemeToggle } from "@/components/ThemeToggle";
import { LanguageSwitcher } from "@/components/LanguageSwitcher";
import FloorIndicator from "@/components/FloorIndicator";
import { useLanguage } from "@/context/LanguageContext";
import NavigationSteps from "@/components/NavigationSteps";
import FloorMap from "@/components/FloorMap";
import roomsData from "@/data/rooms.json";
import facultyData from "@/data/faculty.json";
import routesData from "@/data/routes.json";
import locationsData from "@/data/locations.json";
import { pathfinder } from "@/utils/PathfindingEngine";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "@/components/ui/dialog";

const Navigation = () => {
  const navigate = useNavigate();
  const { t } = useLanguage();
  const { toast } = useToast();
  const [searchParams] = useSearchParams();
  const [currentStep, setCurrentStep] = useState(0);
  const [arrived, setArrived] = useState(false);
  const [routeError, setRouteError] = useState(false);
  const [dynamicSteps, setDynamicSteps] = useState<any[] | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [navigationSource, setNavigationSource] = useState<"dynamic" | "static" | null>(null);

  // New State for Manual Floor Viewing
  const [viewedFloor, setViewedFloor] = useState<string>("ground");
  const [showInfoModal, setShowInfoModal] = useState(false);
  const [selectedRoomStaff, setSelectedRoomStaff] = useState<any[]>([]);
  const [selectedRoomName, setSelectedRoomName] = useState("");
  
  // State for expanded image view
  const [expandedImage, setExpandedImage] = useState<{ url: string; name: string } | null>(null);

  const handleMapClick = (roomId: string) => {
    const room = roomsData.rooms.find(r => r.id === roomId);
    if (!room) return;

    // Find staff
    const staff = facultyData.faculty.filter((f: any) => f.location_id === roomId);
    if (staff.length > 0) {
      setSelectedRoomStaff(staff);
      setSelectedRoomName(room.name);
      setShowInfoModal(true);
    } else {
      toast({
        title: room.name,
        description: t("no_staff"),
        duration: 2000,
      });
    }
  };

  const destinationId = searchParams.get("to");
  const startId = searchParams.get("from");

  const destination = roomsData.rooms.find((r) => r.id === destinationId);
  const startLocation = locationsData.startingPoints.find((l) => l.id === startId);

  const routes = routesData.routes as Record<string, Record<string, any[]>>;

  useEffect(() => {
    const calculateRoute = async () => {
      if (!destinationId || !startId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setRouteError(false);

      try {
        const path = pathfinder.findPath(startId, destinationId);

        if (path) {
          const steps = pathfinder.generateSteps(path);
          const routeSteps = steps.map((s, idx) => ({
            ...s,
            step: idx + 1,
            landmark: s.landmark || "Navigation point"
          }));

          if (routeSteps.length >= 2) {
            setDynamicSteps(routeSteps);
            setNavigationSource("dynamic");
            setCurrentStep(0);
            setViewedFloor(routeSteps[0].floor); // Init viewed floor
            setIsLoading(false);
            return;
          }
        }

        console.warn("Pathfinding failed locally, falling back to static routes.");
      } catch (error) {
        console.error("Pathfinding error:", error);
      }

      const staticSteps = routes[destinationId]?.[startId];
      if (staticSteps && staticSteps.length >= 2) {
        setDynamicSteps(staticSteps);
        setNavigationSource("static");
        setCurrentStep(0);
        setViewedFloor(staticSteps[0].floor); // Init viewed floor
        toast({
          title: "Alternate path engaged",
          description: "Using pre-calculated navigation path.",
          className: "bg-secondary text-secondary-foreground border-primary/20",
        });
      } else {
        setRouteError(true);
      }
      setIsLoading(false);
    };

    if (destination && startLocation) {
      calculateRoute();
    } else if (!isLoading) {
      navigate("/");
    }
  }, [destinationId, startId, destination, startLocation, routes, navigate]);

  const steps = dynamicSteps;

  // Auto-switch floor when step changes
  useEffect(() => {
    if (steps && steps[currentStep]) {
      const stepFloor = steps[currentStep].floor;
      if (stepFloor !== viewedFloor) {
        setViewedFloor(stepFloor);

        // Show cue only if it's a floor change during active nav
        // Avoid showing on initial load (currentStep 0 check might be needed if we want to suppress first one, but maybe okay)
        if (currentStep > 0) {
          toast({
            title: `Switching to ${stepFloor.charAt(0).toUpperCase() + stepFloor.slice(1)} Floor`,
            description: "Map updated to match your route.",
            duration: 2000,
            className: "bg-primary/90 text-primary-foreground border-none"
          });
        }
      }
    }
  }, [currentStep, steps]);

  const handleVoice = () => {
    if (!("speechSynthesis" in window) || !steps || !steps[currentStep]) return;
    if (window.speechSynthesis.paused) window.speechSynthesis.resume();
    const text = steps[currentStep].instruction;
    const cleanText = text.replace(/[\u{1F600}-\u{1F6FF}\u{1F300}-\u{1F5FF}\u{1F680}-\u{1F6FF}\u{1F1E0}-\u{1F1FF}\u{2700}-\u{27BF}\u{1F900}-\u{1F9FF}\u{1F018}-\u{1F273}\u{2600}-\u{26FF}\u{1F800}-\u{1F8FF}]/gu, '');
    const speak = () => {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(cleanText);
      utterance.rate = 1.4;
      const voices = window.speechSynthesis.getVoices();
      const preferredVoice = voices.find(v => v.lang.includes("en-US")) || voices[0];
      if (preferredVoice) utterance.voice = preferredVoice;
      window.speechSynthesis.speak(utterance);
    };
    if (window.speechSynthesis.getVoices().length === 0) {
      window.speechSynthesis.addEventListener('voiceschanged', speak, { once: true });
    } else {
      speak();
    }
  };

  useEffect(() => {
    if (steps && steps.length > 0) handleVoice();
  }, [currentStep, steps]);

  if (isLoading) return <div className="min-h-screen bg-background flex items-center justify-center"><div className="w-12 h-12 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto"></div></div>;
  if (!destination || !startLocation) return null;
  if (routeError || !steps) return <div>Route Error</div>;

  const currentStepData = steps[currentStep];

  // Derive all floors involved in route for highlighting
  const routeFloors = Array.from(new Set(steps.map(s => s.floor)));

  const handleNextStep = () => {
    // Wait for speech to finish before proceeding
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      if (window.speechSynthesis.speaking) {
        // Wait for speech to complete
        const checkSpeech = setInterval(() => {
          if (!window.speechSynthesis.speaking) {
            clearInterval(checkSpeech);
            if (currentStep < steps.length - 1) setCurrentStep((prev) => prev + 1);
            else setArrived(true);
          }
        }, 100);
        return;
      }
    }
    if (currentStep < steps.length - 1) setCurrentStep((prev) => prev + 1);
    else setArrived(true);
  };

  const handlePrevStep = () => {
    if (currentStep > 0) setCurrentStep((prev) => prev - 1);
  };

  if (arrived) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 bg-background/50">
        <div className="text-center space-y-6 animate-fade-in max-w-sm">
          <div className="w-24 h-24 mx-auto rounded-full bg-success/10 flex items-center justify-center shadow-inner ring-1 ring-success/20">
            <CheckCircle2 className="h-12 w-12 text-success" />
          </div>
          <div>
            <h1 className="text-2xl font-bold mb-2 font-mono">{t("arrived")}</h1>
            <p className="text-muted-foreground text-lg">{destination.name}</p>
          </div>
          <button onClick={() => navigate("/")} className="py-3 px-8 rounded-xl bg-primary text-primary-foreground font-medium transition-all hover:bg-primary/90 hover:scale-105 shadow-lg shadow-primary/25">{t("start_nav")}</button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background flex flex-col transition-colors duration-300 lg:flex-row lg:h-screen lg:overflow-hidden">
      {/* Header Mobile Only */}
      <header className="py-4 px-4 border-b border-border bg-background/80 backdrop-blur-md sticky top-0 z-50 lg:hidden">
        <div className="flex items-center justify-between">
          <button onClick={() => navigate("/")} className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors group">
            <div className="p-1.5 rounded-full bg-secondary/50 group-hover:bg-secondary transition-colors"><ArrowLeft className="h-4 w-4" /></div>
            <span className="text-sm font-medium">Back</span>
          </button>
          <div className="flex items-center gap-2">
            <a href="https://snjb.org/tour/" target="_blank" rel="noopener noreferrer" className="p-2 rounded-full bg-secondary/50 text-foreground/80 hover:bg-secondary hover:text-primary transition-all active:scale-95" title={t("virtual_tour")}>
              <ExternalLink className="h-5 w-5" />
            </a>
            <LanguageSwitcher />
            <ThemeToggle />
            <button onClick={handleVoice} className="p-2 rounded-full bg-secondary/50 text-foreground/80 hover:bg-secondary hover:text-primary transition-all active:scale-95"><Volume2 className="h-5 w-5" /></button>
          </div>
        </div>
      </header>

      {/* LEFT PANEL: Controls & Steps */}
      <div className="flex-1 flex flex-col overflow-hidden lg:w-[35%] lg:border-r lg:border-border lg:bg-card/30">
        <div className="hidden lg:flex items-center justify-between p-6 border-b border-border">
          <button onClick={() => navigate("/")} className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors group">
            <div className="p-2 rounded-full bg-secondary/50 group-hover:bg-secondary transition-colors"><ArrowLeft className="h-5 w-5" /></div>
            <span className="text-lg font-medium">{t("back_home")}</span>
          </button>
          <div className="flex gap-4">
            <a href="https://snjb.org/tour/" target="_blank" rel="noopener noreferrer" className="p-2 rounded-full bg-secondary/50 text-foreground/80 hover:bg-secondary hover:text-primary transition-all active:scale-95 flex items-center gap-2" title={t("virtual_tour")}>
              <ExternalLink className="h-5 w-5" />
              <span className="text-sm font-semibold hidden xl:inline">{t("virtual_tour")}</span>
            </a>
            <LanguageSwitcher />
            <ThemeToggle /><button onClick={handleVoice} className="p-2 rounded-full bg-secondary/50 text-foreground/80 hover:bg-secondary hover:text-primary transition-all active:scale-95"><Volume2 className="h-5 w-5" /></button></div>
        </div>

        <div className="px-5 py-4 border-b border-border/50 bg-card/50 backdrop-blur-sm lg:p-6">
          <div className="flex items-center gap-2 text-xs font-semibold text-primary uppercase tracking-wider mb-1"><MapPin className="h-3.5 w-3.5" /><span>{t("nav_to")}</span></div>
          <h1 className="font-bold text-xl font-mono text-foreground lg:text-3xl lg:mb-2">{destination.name}</h1>
          <p className="text-sm text-muted-foreground mt-0.5 lg:text-base">{t("from")} {startLocation.name}</p>
        </div>

        {/* Floor Indicator - Context for Progress */}
        <div className="py-4 px-4 lg:px-6">
          <FloorIndicator currentFloor={currentStepData.floor} destinationFloor={destination.floor} />
        </div>

        <div className="flex-1 overflow-y-auto custom-scrollbar p-4 lg:p-6">
          <div className="block lg:hidden rounded-2xl overflow-hidden border border-border shadow-lg bg-card/40 backdrop-blur-sm p-1 mb-6">
            <FloorMap
              floor={viewedFloor}
              focusId={currentStepData.floor === viewedFloor ? currentStepData.focus : ""}
              landmark={currentStepData.floor === viewedFloor ? currentStepData.landmark : ""}
              onFloorChange={setViewedFloor}
              routeFloors={routeFloors}
              onRoomClick={handleMapClick}
            />
          </div>
          <NavigationSteps steps={steps} currentStep={currentStep} onNextStep={handleNextStep} onPrevStep={handlePrevStep} />
        </div>
      </div>

      {/* RIGHT PANEL: Big Map (Desktop) */}
      <div className="hidden lg:flex lg:flex-1 lg:flex-col lg:bg-map-background lg:relative overflow-hidden">
        <div className="absolute inset-4 rounded-3xl overflow-hidden border border-border/50 shadow-2xl bg-card/10 backdrop-blur-sm">
          <FloorMap
            floor={viewedFloor}
            focusId={currentStepData.floor === viewedFloor ? currentStepData.focus : ""}
            landmark={currentStepData.floor === viewedFloor ? currentStepData.landmark : ""}
            onFloorChange={setViewedFloor}
            routeFloors={routeFloors}
            showVerticalSwitcher={true}
            onRoomClick={handleMapClick}
          />
        </div>
      </div>
      {/* Staff Info Modal */}
      <Dialog open={showInfoModal} onOpenChange={setShowInfoModal}>
        <DialogContent className="sm:max-w-md max-h-[85vh] overflow-hidden flex flex-col">
          <DialogHeader>
            <DialogTitle className="text-xl leading-snug break-words pr-4">{selectedRoomName}</DialogTitle>
            <DialogDescription>{t("staff_info")}</DialogDescription>
          </DialogHeader>
          <div className="grid grid-cols-2 gap-3 mt-2 overflow-y-auto p-1 custom-scrollbar">
            {selectedRoomStaff.map((f: any) => (
              <div key={f.id} className="bg-muted/50 p-3 rounded-xl border border-border flex flex-col items-center text-center h-full">
                <div 
                  onClick={() => f.image && setExpandedImage({ url: f.image, name: f.name })}
                  className="w-32 h-32 rounded-full overflow-hidden bg-background mb-3 border-4 border-primary/20 shadow-md relative shrink-0 hover:scale-105 transition-transform cursor-pointer"
                >
                  {f.image ? (
                    <img src={f.image} alt={f.name} className="w-full h-full object-cover" />
                  ) : (
                    <User className="w-full h-full p-6 text-muted-foreground" />
                  )}
                </div>
                <div className="text-sm font-bold text-foreground leading-tight line-clamp-2">{f.name}</div>
                <div className="text-xs text-muted-foreground mt-1 line-clamp-2">{f.designation}</div>
              </div>
            ))}
          </div>
        </DialogContent>
      </Dialog>

      {/* Expanded Image Modal */}
      <Dialog open={!!expandedImage} onOpenChange={() => setExpandedImage(null)}>
        <DialogContent className="sm:max-w-2xl max-h-[90vh] overflow-hidden flex flex-col p-0 bg-black/90 border-primary/20">
          <button
            onClick={() => setExpandedImage(null)}
            className="absolute top-4 right-4 p-2 rounded-full bg-primary hover:bg-primary/80 text-primary-foreground transition-colors z-50"
          >
            <X className="h-5 w-5" />
          </button>
          <div className="flex items-center justify-center flex-1 p-4">
            {expandedImage && (
              <div className="flex flex-col items-center justify-center w-full h-full">
                <img 
                  src={expandedImage.url} 
                  alt={expandedImage.name} 
                  className="max-w-full max-h-[80vh] object-contain rounded-lg shadow-2xl"
                />
                <p className="mt-4 text-center text-foreground text-sm font-medium">{expandedImage.name}</p>
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default Navigation;
