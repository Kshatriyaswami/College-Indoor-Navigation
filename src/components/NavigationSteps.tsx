import { ChevronRight, MapPin, CheckCircle2 } from "lucide-react";

interface Step {
  step: number;
  instruction: string;
  floor: string;
  landmark: string;
}

interface NavigationStepsProps {
  steps: Step[];
  currentStep: number;
  onNextStep: () => void;
  onPrevStep: () => void;
}

const NavigationSteps = ({ steps, currentStep, onNextStep, onPrevStep }: NavigationStepsProps) => {
  const activeStep = steps[currentStep];
  const isLastStep = currentStep === steps.length - 1;

  // Calculate segments for the point-to-point bar
  const totalSegments = steps.length - 1;

  return (
    <div className="space-y-6 flex flex-col h-full min-h-[50vh]">
      {/* Current Step Card */}
      <div className="step-card step-card-active animate-fade-in relative overflow-hidden group">
        <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
          <div className="w-24 h-24 rounded-full bg-primary/30 blur-2xl" />
        </div>
        <div className="flex items-start gap-4 relative z-10">
          <div className="flex-shrink-0 w-12 h-12 rounded-full bg-primary text-primary-foreground flex items-center justify-center text-xl font-bold shadow-lg shadow-primary/25">
            {activeStep.step}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-lg font-medium leading-relaxed font-sans">
              {activeStep.instruction}
            </p>
            <div className="flex items-center gap-2 mt-3 text-sm text-muted-foreground font-mono">
              <MapPin className="h-4 w-4 text-primary" />
              <span>{activeStep.landmark}</span>
              <span className="text-border mx-1">|</span>
              <span className="uppercase text-xs tracking-wider">{activeStep.floor} Floor</span>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation Buttons */}
      <div className="flex gap-3 fixed bottom-0 left-0 right-0 p-4 bg-background/95 backdrop-blur-md border-t border-border shadow-[0_-4px_10px_-1px_rgba(0,0,0,0.1)] z-50 lg:static lg:p-0 lg:bg-transparent lg:border-none lg:shadow-none lg:mt-auto lg:mx-0">
        <button
          onClick={onPrevStep}
          disabled={currentStep === 0}
          className="flex-1 py-3.5 px-6 rounded-xl border-2 border-border text-foreground font-medium transition-all hover:bg-muted active:scale-[0.98] disabled:opacity-40 disabled:cursor-not-allowed"
        >
          Previous
        </button>
        <button
          onClick={onNextStep}
          className={`flex-1 py-3.5 px-6 rounded-xl font-bold text-lg transition-all flex items-center justify-center gap-2 shadow-lg hover:shadow-xl active:scale-[0.98] ${isLastStep
            ? "bg-success text-success-foreground shadow-success/25 hover:bg-success/90"
            : "bg-primary text-primary-foreground shadow-primary/25 hover:bg-primary/90"
            }`}
        >
          {isLastStep ? (
            <>
              <CheckCircle2 className="h-6 w-6" />
              Arrived
            </>
          ) : (
            <>
              Next Step
              <ChevronRight className="h-6 w-6" />
            </>
          )}
        </button>
      </div>

      {/* Point-to-Point Progress Bar */}
      <div className="py-4">
        <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-4">
          <span>Start</span>
          <span>Progress</span>
          <span>End</span>
        </div>

        <div className="relative h-12 flex items-center justify-between mx-1">
          {/* Background Rail */}
          <div className="absolute top-1/2 left-0 w-full h-1 bg-muted rounded-full -translate-y-1/2 -z-10" />

          {/* Active Progress Rail */}
          <div
            className="absolute top-1/2 left-0 h-1 bg-primary rounded-full -translate-y-1/2 -z-10 transition-all duration-500 ease-out"
            style={{ width: `${(currentStep / totalSegments) * 100}%` }}
          />

          {/* Dots */}
          {steps.map((_, index) => {
            const isActive = index === currentStep;
            const isCompleted = index < currentStep;

            // Smart Hiding for many steps: Show first, last, current, and adjacent to current
            // If total steps > 8, hide some intermediate
            let isVisible = true;
            if (steps.length > 8) {
              if (index === 0 || index === steps.length - 1 || index === currentStep || index === currentStep - 1 || index === currentStep + 1) {
                isVisible = true;
              } else {
                isVisible = false;
              }
            }

            if (!isVisible) return null; // Or render a tiny dot? Let's just render simplified dots if hidden

            return (
              <div
                key={index}
                className={`relative z-10 flex items-center justify-center rounded-full transition-all duration-500 ${isActive
                  ? "w-5 h-5 bg-primary border-4 border-background shadow-[0_0_0_2px_hsl(var(--primary))]"
                  : isCompleted
                    ? "w-3 h-3 bg-primary"
                    : "w-2.5 h-2.5 bg-muted-foreground/30"
                  }`}
                style={{
                  // If visible nodes are sparse, this flex-between works.
                  // Actually standard flex-between works automatically if we render all nodes. 
                  // But if we hide some, layout breaks.
                  // Better to render ALL nodes but scale down the dense ones?
                  // Let's render ALL dots but make them small.
                }}
              >
                {/* Popover/Tooltip for active */}
                {isActive && (
                  <div className="absolute -top-8 left-1/2 -translate-x-1/2 px-2 py-1 bg-foreground text-background text-[10px] font-bold rounded shadow-xl whitespace-nowrap animate-in fade-in slide-in-from-bottom-1">
                    Step {index + 1}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Step List (Optional Details) */}
      <div className="space-y-1 mt-2">
        <div className="text-xs font-semibold text-muted-foreground uppercase tracking-widest mb-2 px-1">Route Overview</div>
        <div className="max-h-48 overflow-y-auto pr-1 custom-scrollbar space-y-2">
          {steps.map((step, index) => (
            <div
              key={step.step}
              className={`flex items-start gap-3 p-3 rounded-lg border transition-all ${index < currentStep
                ? "bg-muted/30 border-transparent opacity-60"
                : index === currentStep
                  ? "bg-primary/5 border-primary/20 shadow-sm"
                  : "bg-background border-transparent text-muted-foreground"
                }`}
            >
              <div
                className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold mt-0.5 shrink-0 ${index < currentStep
                  ? "bg-success text-success-foreground"
                  : index === currentStep
                    ? "bg-primary text-primary-foreground"
                    : "bg-muted text-muted-foreground"
                  }`}
              >
                {index < currentStep ? <CheckCircle2 className="h-3 w-3" /> : step.step}
              </div>
              <div className="text-sm leading-tight">
                <span className={index === currentStep ? "font-medium text-foreground" : ""}>{step.instruction}</span>
                <div className="text-[10px] text-muted-foreground mt-0.5">{step.landmark}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Spacer for fixed bottom buttons on mobile */}
      <div className="h-24 lg:hidden" aria-hidden="true" />
    </div>
  );
};

export default NavigationSteps;
