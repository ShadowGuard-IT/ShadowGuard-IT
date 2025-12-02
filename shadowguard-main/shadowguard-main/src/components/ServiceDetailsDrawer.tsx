import { CheckCircle, XCircle, Trash2, Activity, Clock, HardDrive } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Drawer,
  DrawerClose,
  DrawerContent,
  DrawerDescription,
  DrawerFooter,
  DrawerHeader,
  DrawerTitle,
} from "@/components/ui/drawer";
import { RiskBadge } from "@/components/RiskBadge";
import { StatusBadge } from "@/components/StatusBadge";
import { Separator } from "@/components/ui/separator";
import { ScrollArea } from "@/components/ui/scroll-area";

type RiskLevel = "low" | "medium" | "high" | "critical";
type Status = "approved" | "pending" | "blocked";

interface Service {
  id: string;
  name: string;
  domain: string;
  category: string;
  riskLevel: RiskLevel;
  status: Status;
  firstSeen: string;
  lastSeen: string;
}

interface ServiceDetailsDrawerProps {
  service: Service | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onApprove: (id: string) => void;
  onBlock: (id: string) => void;
  onDelete: (id: string) => void;
}

export function ServiceDetailsDrawer({
  service,
  open,
  onOpenChange,
  onApprove,
  onBlock,
  onDelete,
}: ServiceDetailsDrawerProps) {
  if (!service) return null;

  const handleAction = (action: () => void) => {
    action();
    onOpenChange(false);
  };

  const riskBreakdown = {
    dataExfiltration: service.riskLevel === "critical" || service.riskLevel === "high" ? "High" : "Low",
    encryption: service.riskLevel === "low" ? "Strong" : "Weak",
    compliance: service.riskLevel === "low" || service.riskLevel === "medium" ? "Compliant" : "Non-Compliant",
    authentication: service.riskLevel === "critical" ? "Weak" : "Strong",
  };

  const telemetryData = [
    { label: "Total Requests", value: "1,247" },
    { label: "Data Transferred", value: "2.4 GB" },
    { label: "Active Users", value: "23" },
    { label: "Last Activity", value: "5 minutes ago" },
  ];

  const activityTimeline = [
    { time: "2024-01-20 14:32", event: "Service accessed by user@company.com", type: "info" },
    { time: "2024-01-20 12:15", event: "Large file upload detected (245 MB)", type: "warning" },
    { time: "2024-01-19 16:45", event: "New user connected to service", type: "info" },
    { time: "2024-01-19 09:22", event: "Service configuration changed", type: "warning" },
  ];

  const relatedProcesses = [
    { name: "chrome.exe", path: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" },
    { name: "outlook.exe", path: "C:\\Program Files\\Microsoft Office\\Office16\\outlook.exe" },
    { name: "teams.exe", path: "C:\\Users\\Admin\\AppData\\Local\\Microsoft\\Teams\\current\\Teams.exe" },
  ];

  return (
    <Drawer open={open} onOpenChange={onOpenChange}>
      <DrawerContent className="max-h-[90vh]">
        <DrawerHeader>
          <DrawerTitle className="text-2xl">{service.name}</DrawerTitle>
          <DrawerDescription>{service.domain}</DrawerDescription>
        </DrawerHeader>
        
        <ScrollArea className="px-6 pb-6">
          <div className="space-y-6">
            {/* Overview */}
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <span className="text-sm text-muted-foreground">Risk:</span>
                <RiskBadge level={service.riskLevel} />
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm text-muted-foreground">Status:</span>
                <StatusBadge status={service.status} />
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm text-muted-foreground">Category:</span>
                <span className="text-sm font-medium">{service.category}</span>
              </div>
            </div>

            <Separator />

            {/* Risk Breakdown */}
            <div>
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <Activity className="h-5 w-5" />
                Risk Breakdown
              </h3>
              <div className="grid grid-cols-2 gap-4">
                <div className="p-3 bg-muted rounded-lg">
                  <div className="text-xs text-muted-foreground mb-1">Data Exfiltration Risk</div>
                  <div className="text-sm font-medium">{riskBreakdown.dataExfiltration}</div>
                </div>
                <div className="p-3 bg-muted rounded-lg">
                  <div className="text-xs text-muted-foreground mb-1">Encryption</div>
                  <div className="text-sm font-medium">{riskBreakdown.encryption}</div>
                </div>
                <div className="p-3 bg-muted rounded-lg">
                  <div className="text-xs text-muted-foreground mb-1">Compliance</div>
                  <div className="text-sm font-medium">{riskBreakdown.compliance}</div>
                </div>
                <div className="p-3 bg-muted rounded-lg">
                  <div className="text-xs text-muted-foreground mb-1">Authentication</div>
                  <div className="text-sm font-medium">{riskBreakdown.authentication}</div>
                </div>
              </div>
            </div>

            <Separator />

            {/* Telemetry */}
            <div>
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <HardDrive className="h-5 w-5" />
                Telemetry
              </h3>
              <div className="grid grid-cols-2 gap-4">
                {telemetryData.map((item) => (
                  <div key={item.label} className="p-3 bg-muted rounded-lg">
                    <div className="text-xs text-muted-foreground mb-1">{item.label}</div>
                    <div className="text-sm font-medium">{item.value}</div>
                  </div>
                ))}
              </div>
            </div>

            <Separator />

            {/* Activity Timeline */}
            <div>
              <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                <Clock className="h-5 w-5" />
                Activity Timeline
              </h3>
              <div className="space-y-3">
                {activityTimeline.map((activity, index) => (
                  <div key={index} className="flex gap-3 p-3 bg-muted rounded-lg">
                    <div className="flex-1">
                      <div className="text-xs text-muted-foreground mb-1">{activity.time}</div>
                      <div className="text-sm">{activity.event}</div>
                    </div>
                    <div className={`text-xs px-2 py-1 rounded h-fit ${
                      activity.type === "warning" 
                        ? "bg-risk-medium/10 text-risk-medium border border-risk-medium/20" 
                        : "bg-muted-foreground/10 text-muted-foreground"
                    }`}>
                      {activity.type}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <Separator />

            {/* Related Processes */}
            <div>
              <h3 className="text-lg font-semibold mb-3">Related Processes</h3>
              <div className="space-y-2">
                {relatedProcesses.map((process, index) => (
                  <div key={index} className="p-3 bg-muted rounded-lg">
                    <div className="text-sm font-medium mb-1">{process.name}</div>
                    <div className="text-xs text-muted-foreground">{process.path}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </ScrollArea>

        <DrawerFooter className="flex-row gap-2 border-t">
          <Button
            variant="default"
            onClick={() => handleAction(() => onApprove(service.id))}
            className="flex-1"
          >
            <CheckCircle className="h-4 w-4" />
            Approve
          </Button>
          <Button
            variant="destructive"
            onClick={() => handleAction(() => onBlock(service.id))}
            className="flex-1"
          >
            <XCircle className="h-4 w-4" />
            Block
          </Button>
          <Button
            variant="outline"
            onClick={() => handleAction(() => onDelete(service.id))}
            className="flex-1"
          >
            <Trash2 className="h-4 w-4" />
            Delete
          </Button>
          <DrawerClose asChild>
            <Button variant="ghost">Close</Button>
          </DrawerClose>
        </DrawerFooter>
      </DrawerContent>
    </Drawer>
  );
}
