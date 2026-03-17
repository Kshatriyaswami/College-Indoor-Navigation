interface SimplifiedMapProps {
  floor: string;
  landmark: string;
}

const SimplifiedMap = ({ floor, landmark }: SimplifiedMapProps) => {
  const getFloorLabel = (f: string) => {
    if (f === "G") return "Ground Floor";
    return `Floor ${f}`;
  };

  return (
    <div className="nav-card p-0 overflow-hidden">
      <div className="bg-gradient-to-br from-primary/5 to-secondary/20 p-8">
        <svg
          viewBox="0 0 400 300"
          className="w-full h-auto"
          xmlns="http://www.w3.org/2000/svg"
        >
          {/* Building outline */}
          <rect
            x="40"
            y="40"
            width="320"
            height="220"
            rx="8"
            fill="none"
            stroke="hsl(var(--border))"
            strokeWidth="2"
          />

          {/* Corridor */}
          <rect
            x="60"
            y="120"
            width="280"
            height="60"
            rx="4"
            fill="hsl(var(--muted))"
            stroke="hsl(var(--border))"
            strokeWidth="1"
          />

          {/* Rooms on top */}
          <rect x="60" y="50" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />
          <rect x="130" y="50" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />
          <rect x="200" y="50" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />
          <rect x="270" y="50" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />

          {/* Rooms on bottom */}
          <rect x="60" y="190" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />
          <rect x="130" y="190" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />
          <rect x="200" y="190" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />
          <rect x="270" y="190" width="60" height="60" rx="4" fill="hsl(var(--card))" stroke="hsl(var(--border))" />

          {/* Staircase */}
          <rect x="340" y="130" width="15" height="40" rx="2" fill="hsl(var(--secondary))" stroke="hsl(var(--primary))" strokeWidth="2" />

          {/* Current position indicator */}
          <circle cx="200" cy="150" r="10" fill="hsl(var(--primary))" className="animate-pulse" />
          <circle cx="200" cy="150" r="16" fill="none" stroke="hsl(var(--primary))" strokeWidth="2" opacity="0.5" />

          {/* You are here label */}
          <text x="200" y="175" textAnchor="middle" className="text-xs fill-primary font-medium">
            You
          </text>
        </svg>
      </div>
      <div className="p-4 border-t border-border bg-card">
        <div className="flex justify-between items-center">
          <span className="text-sm font-medium">{getFloorLabel(floor)}</span>
          <span className="text-sm text-muted-foreground">{landmark}</span>
        </div>
      </div>
    </div>
  );
};

export default SimplifiedMap;
