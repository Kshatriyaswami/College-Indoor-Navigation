import { useEffect, useRef, useState } from "react";
import { ZoomIn, ZoomOut, RotateCcw, Map as MapIcon, Layers } from "lucide-react";
import floorsData from "@/data/floors.json";
import { useLanguage } from "@/context/LanguageContext";

interface FloorMapProps {
  floor: string;
  focusId: string;
  landmark: string;
  onFloorChange?: (floorId: string) => void;
  onRoomClick?: (roomId: string) => void;
  routeFloors?: string[];
  showVerticalSwitcher?: boolean;
}

const FLOOR_MAP_FILES: Record<string, string> = {
  "ground": "/maps/ground_floor.svg",
  "first": "/maps/first_floor.svg",
  "second": "/maps/second_floor.svg",
  "third": "/maps/third_floor.svg",
  "basement": "/maps/basement_floor.svg",
};

const FloorMap = ({ floor, focusId, landmark, onFloorChange, onRoomClick, routeFloors = [], showVerticalSwitcher = false }: FloorMapProps) => {
  const { t } = useLanguage();
  const containerRef = useRef<HTMLDivElement>(null);
  const svgContainerRef = useRef<HTMLDivElement>(null);
  const [svgContent, setSvgContent] = useState<string>("");
  const [scale, setScale] = useState(1);
  const [position, setPosition] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [isLoading, setIsLoading] = useState(true);

  const getFloorLabel = (f: string) => {
    switch (f) {
      case "basement": return "Basement";
      case "ground": return "Ground";
      case "first": return "1st Floor";
      case "second": return "2nd Floor";
      case "third": return "3rd Floor";
      default: return f.charAt(0).toUpperCase() + f.slice(1);
    }
  };

  // Load SVG content
  useEffect(() => {
    const loadSvg = async () => {
      setIsLoading(true);
      const mapFile = FLOOR_MAP_FILES[floor] || FLOOR_MAP_FILES["ground"];
      try {
        const response = await fetch(mapFile);
        if (!response.ok) throw new Error("Map not found");
        const text = await response.text();
        setSvgContent(text);
      } catch (error) {
        console.error("Failed to load floor map:", error);
        setSvgContent("");
      }
      setIsLoading(false);
    };
    loadSvg();
  }, [floor]);

  // Apply focus highlighting and center on element (Only if focusId is present)
  useEffect(() => {
    if (!svgContent || !svgContainerRef.current || !containerRef.current) return;

    const container = svgContainerRef.current;
    const svgElement = container.querySelector("svg");
    if (!svgElement) return;

    // Force SVG dimensions to container
    svgElement.setAttribute("width", "100%");
    svgElement.setAttribute("height", "100%");
    svgElement.style.display = "block";

    // Clear previous highlighting
    svgElement.querySelectorAll(".focused-element, .dimmed-element").forEach((el) => {
      el.classList.remove("focused-element", "dimmed-element");
    });

    if (focusId) {
      // Find the focus element
      const focusedElement = svgElement.querySelector(`#${focusId}`) as SVGGraphicsElement | null;

      if (focusedElement) {
        // Dim others
        svgElement.querySelectorAll("g, rect, path, circle").forEach((el) => {
          if (el !== focusedElement && !focusedElement.contains(el)) {
            el.classList.add("dimmed-element");
          }
        });
        focusedElement.classList.add("focused-element");

        // Auto-centering calculation
        try {
          const bbox = focusedElement.getBBox();
          const containerRect = containerRef.current.getBoundingClientRect();
          const viewBox = svgElement.viewBox.baseVal || { width: 800, height: 600 };

          const baseScaleX = containerRect.width / viewBox.width;
          const baseScaleY = containerRect.height / viewBox.height;
          const basePixelsPerUnit = Math.min(baseScaleX, baseScaleY);

          // Zoom logic
          const targetZoom = (containerRect.width * 0.4) / (Math.max(bbox.width, bbox.height) * basePixelsPerUnit);
          const newScale = Math.max(1, Math.min(targetZoom, 3));

          const centerX = bbox.x + bbox.width / 2;
          const centerY = bbox.y + bbox.height / 2;

          const newX = (containerRect.width / 2) - (centerX * basePixelsPerUnit * newScale);
          const newY = (containerRect.height / 2) - (centerY * basePixelsPerUnit * newScale);

          setScale(newScale);
          setPosition({ x: newX, y: newY });
        } catch (err) {
          // Fallback
        }
      }
    }
  }, [svgContent, focusId, floor]); // Re-run when floor changes to re-center if needed, or if focus changes

  const handleZoomIn = () => setScale(s => Math.min(s + 0.3, 5));
  const handleZoomOut = () => setScale(s => Math.max(s - 0.3, 0.5));
  const handleReset = () => { setScale(1); setPosition({ x: 0, y: 0 }); };

  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    setDragStart({ x: e.clientX - position.x, y: e.clientY - position.y });
  };
  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging) return;
    setPosition({ x: e.clientX - dragStart.x, y: e.clientY - dragStart.y });
  };
  const handleMouseUp = () => setIsDragging(false);

  const handleClick = (e: React.MouseEvent) => {
    if (isDragging) return; // Ignore clicks if dragging (simple heuristic, maybe track delta)
    // Actually, simple click vs drag distinction is better handled by checking drag distance
    // But for now, let's just check target
    const target = e.target as Element;
    // Walk up to find ID
    const element = target.closest('[id]');
    if (element && element.id && onRoomClick) {
      // Filter out structural IDs if needed (e.g. wall-*, etc)
      // For now, pass everything. The parent checks if it's a valid room.
      onRoomClick(element.id);
    }
  };

  return (
    <div className="nav-card p-0 overflow-hidden border-2 border-primary/20 bg-card/30 backdrop-blur-md h-full flex flex-col relative group/map">
      <div
        ref={containerRef}
        className="relative flex-1 overflow-hidden cursor-grab active:cursor-grabbing bg-map-background transition-colors duration-500 min-h-[300px]"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onClick={handleClick}
      >
        {isLoading ? (
          <div className="flex flex-col items-center justify-center h-full gap-3">
            <div className="w-10 h-10 border-4 border-primary border-t-transparent rounded-full animate-spin" />
            <span className="text-xs font-medium animate-pulse">Loading Visual Atlas...</span>
          </div>
        ) : svgContent ? (
          <div
            ref={svgContainerRef}
            className="floor-map-svg w-full h-full transform-gpu"
            style={{
              transform: `translate(${position.x}px, ${position.y}px) scale(${scale})`,
              transformOrigin: "0 0",
              transition: isDragging ? "none" : "transform 0.6s cubic-bezier(0.23, 1, 0.32, 1)",
            }}
            dangerouslySetInnerHTML={{ __html: svgContent }}
          />
        ) : (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground gap-2">
            <MapIcon className="h-8 w-8 opacity-20" />
            <span className="text-sm">Map Data Unavailable</span>
          </div>
        )}

        {/* Map Controls */}
        <div className="absolute bottom-4 right-4 flex flex-col gap-2 z-10">
          <button onClick={handleZoomIn} className="p-2.5 rounded-xl bg-background/80 border border-border hover:bg-background transition-all shadow-lg backdrop-blur-md text-primary" title="Zoom In"><ZoomIn className="h-4 w-4" /></button>
          <button onClick={handleZoomOut} className="p-2.5 rounded-xl bg-background/80 border border-border hover:bg-background transition-all shadow-lg backdrop-blur-md text-primary" title="Zoom Out"><ZoomOut className="h-4 w-4" /></button>
          <button onClick={handleReset} className="p-2.5 rounded-xl bg-background/80 border border-border hover:bg-background transition-all shadow-lg backdrop-blur-md text-primary" title="Reset View"><RotateCcw className="h-4 w-4" /></button>
        </div>

        {/* Current Floor & Vertical Switcher */}
        <div className="absolute top-4 right-4 z-20 flex flex-col items-end gap-2">
          {/* Current Floor Badge */}
          <div className="py-2 px-3 rounded-xl bg-background/90 border border-primary/20 backdrop-blur-md shadow-lg flex items-center gap-2 mb-2">
            <Layers className="h-4 w-4 text-primary" />
            <span className="text-sm font-bold text-foreground">{getFloorLabel(floor)}</span>
          </div>

          {/* Desktop Vertical Floor Switcher */}
          {showVerticalSwitcher && (
            <div className="bg-background/80 backdrop-blur-md border border-border rounded-xl p-1.5 shadow-xl flex flex-col gap-1 transition-opacity duration-300 opacity-90 hover:opacity-100">
              {floorsData.floors.slice().reverse().map((f) => {  // Reverse to show top floors at top
                const isActive = f.id === floor;
                const isRelevant = routeFloors.includes(f.id);

                return (
                  <button
                    key={f.id}
                    onClick={() => onFloorChange?.(f.id)}
                    className={`
                                relative w-10 h-10 rounded-lg flex items-center justify-center font-bold text-sm transition-all duration-200
                                ${isActive
                        ? "bg-primary text-primary-foreground shadow-md scale-105 z-10"
                        : "hover:bg-muted text-muted-foreground hover:text-foreground"
                      }
                                ${isRelevant && !isActive ? "bg-primary/10 text-primary border border-primary/20" : ""}
                            `}
                    title={f.name}
                  >
                    {f.shortName}
                    {/* Dot indicator for relevant route floors */}
                    {isRelevant && !isActive && (
                      <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-primary border-2 border-background rounded-full"></span>
                    )}
                  </button>
                )
              })}
            </div>
          )}
        </div>

      </div>

      <div className="p-5 border-t border-border bg-gradient-to-r from-card to-background flex items-center justify-between shrink-0">
        <div className="space-y-1">
          <div className="text-[10px] uppercase tracking-tighter font-bold text-muted-foreground">{t("current_landmark")}</div>
          <div className="text-sm font-semibold truncate max-w-[200px] text-foreground">{landmark || t("exploring_map")}</div>
        </div>
        <div className="text-right">
          <div className="text-[10px] uppercase tracking-tighter font-bold text-muted-foreground">{t("zoom_level")}</div>
          <div className="text-sm font-mono text-foreground">{Math.round(scale * 100)}%</div>
        </div>
      </div>
    </div>
  );
};

export default FloorMap;
