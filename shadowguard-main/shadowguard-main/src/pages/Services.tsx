import { useState } from "react";
import { Search, Download, Trash2, CheckCircle, XCircle, Eye } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { RiskBadge } from "@/components/RiskBadge";
import { StatusBadge } from "@/components/StatusBadge";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  Pagination,
  PaginationContent,
  PaginationEllipsis,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
} from "@/components/ui/pagination";
import { ServiceDetailsDrawer } from "@/components/ServiceDetailsDrawer";
import { toast } from "@/hooks/use-toast";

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

const mockServices: Service[] = [
  { id: "1", name: "Dropbox", domain: "dropbox.com", category: "File Sharing", riskLevel: "high", status: "pending", firstSeen: "2024-01-15", lastSeen: "2024-01-20" },
  { id: "2", name: "Slack", domain: "slack.com", category: "Communication", riskLevel: "low", status: "approved", firstSeen: "2024-01-10", lastSeen: "2024-01-20" },
  { id: "3", name: "GitHub", domain: "github.com", category: "Development", riskLevel: "medium", status: "approved", firstSeen: "2024-01-12", lastSeen: "2024-01-19" },
  { id: "4", name: "WeTransfer", domain: "wetransfer.com", category: "File Sharing", riskLevel: "critical", status: "blocked", firstSeen: "2024-01-18", lastSeen: "2024-01-20" },
  { id: "5", name: "Discord", domain: "discord.com", category: "Communication", riskLevel: "medium", status: "pending", firstSeen: "2024-01-16", lastSeen: "2024-01-20" },
  { id: "6", name: "Notion", domain: "notion.so", category: "Productivity", riskLevel: "low", status: "approved", firstSeen: "2024-01-14", lastSeen: "2024-01-20" },
  { id: "7", name: "Telegram", domain: "telegram.org", category: "Communication", riskLevel: "high", status: "pending", firstSeen: "2024-01-17", lastSeen: "2024-01-20" },
  { id: "8", name: "Google Drive", domain: "drive.google.com", category: "File Sharing", riskLevel: "low", status: "approved", firstSeen: "2024-01-08", lastSeen: "2024-01-20" },
];

export default function Services() {
  const [services] = useState<Service[]>(mockServices);
  const [selectedServices, setSelectedServices] = useState<string[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [riskFilter, setRiskFilter] = useState<string>("all");
  const [categoryFilter, setCategoryFilter] = useState<string>("all");
  const [currentPage, setCurrentPage] = useState(1);
  const [selectedService, setSelectedService] = useState<Service | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);

  const categories = Array.from(new Set(services.map(s => s.category)));
  const itemsPerPage = 50;

  const filteredServices = services.filter(service => {
    const matchesSearch = service.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         service.domain.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesStatus = statusFilter === "all" || service.status === statusFilter;
    const matchesRisk = riskFilter === "all" || service.riskLevel === riskFilter;
    const matchesCategory = categoryFilter === "all" || service.category === categoryFilter;
    return matchesSearch && matchesStatus && matchesRisk && matchesCategory;
  });

  const totalPages = Math.ceil(filteredServices.length / itemsPerPage);
  const paginatedServices = filteredServices.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  const toggleSelectAll = () => {
    if (selectedServices.length === paginatedServices.length) {
      setSelectedServices([]);
    } else {
      setSelectedServices(paginatedServices.map(s => s.id));
    }
  };

  const toggleSelect = (id: string) => {
    setSelectedServices(prev =>
      prev.includes(id) ? prev.filter(sid => sid !== id) : [...prev, id]
    );
  };

  const handleApprove = (id: string) => {
    toast({ title: "Service Approved", description: `Service ${id} has been approved.` });
  };

  const handleBlock = (id: string) => {
    toast({ title: "Service Blocked", description: `Service ${id} has been blocked.` });
  };

  const handleDelete = (id: string) => {
    toast({ title: "Service Deleted", description: `Service ${id} has been deleted.` });
  };

  const handleBulkApprove = () => {
    toast({ title: "Bulk Approve", description: `${selectedServices.length} services approved.` });
    setSelectedServices([]);
  };

  const handleBulkBlock = () => {
    toast({ title: "Bulk Block", description: `${selectedServices.length} services blocked.` });
    setSelectedServices([]);
  };

  const handleExportCSV = () => {
    toast({ title: "Export Started", description: "Downloading CSV file..." });
  };

  const handleViewDetails = (service: Service) => {
    setSelectedService(service);
    setDrawerOpen(true);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-foreground">Services</h1>
      </div>

      {/* Top Action Bar */}
      <div className="flex flex-col gap-4 p-4 bg-card border border-border rounded-lg">
        <div className="flex flex-col lg:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search services or domains..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>
          
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="w-full lg:w-[180px]">
              <SelectValue placeholder="Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Status</SelectItem>
              <SelectItem value="approved">Approved</SelectItem>
              <SelectItem value="pending">Pending</SelectItem>
              <SelectItem value="blocked">Blocked</SelectItem>
            </SelectContent>
          </Select>

          <Select value={riskFilter} onValueChange={setRiskFilter}>
            <SelectTrigger className="w-full lg:w-[180px]">
              <SelectValue placeholder="Risk Level" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Risk Levels</SelectItem>
              <SelectItem value="low">Low</SelectItem>
              <SelectItem value="medium">Medium</SelectItem>
              <SelectItem value="high">High</SelectItem>
              <SelectItem value="critical">Critical</SelectItem>
            </SelectContent>
          </Select>

          <Select value={categoryFilter} onValueChange={setCategoryFilter}>
            <SelectTrigger className="w-full lg:w-[180px]">
              <SelectValue placeholder="Category" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Categories</SelectItem>
              {categories.map(cat => (
                <SelectItem key={cat} value={cat}>{cat}</SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Button variant="outline" onClick={handleExportCSV} className="w-full lg:w-auto">
            <Download className="h-4 w-4" />
            Export CSV
          </Button>
        </div>
      </div>

      {/* Bulk Action Bar */}
      {selectedServices.length > 0 && (
        <div className="flex items-center justify-between p-4 bg-accent border border-border rounded-lg">
          <span className="text-sm font-medium">{selectedServices.length} selected</span>
          <div className="flex gap-2">
            <Button size="sm" onClick={handleBulkApprove}>
              <CheckCircle className="h-4 w-4" />
              Approve
            </Button>
            <Button size="sm" variant="destructive" onClick={handleBulkBlock}>
              <XCircle className="h-4 w-4" />
              Block
            </Button>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="border border-border rounded-lg overflow-hidden bg-card">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-12">
                <Checkbox
                  checked={selectedServices.length === paginatedServices.length && paginatedServices.length > 0}
                  onCheckedChange={toggleSelectAll}
                />
              </TableHead>
              <TableHead>Service</TableHead>
              <TableHead>Domain</TableHead>
              <TableHead>Category</TableHead>
              <TableHead>Risk</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>First Seen</TableHead>
              <TableHead>Last Seen</TableHead>
              <TableHead className="text-right">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {paginatedServices.map((service) => (
              <TableRow key={service.id}>
                <TableCell>
                  <Checkbox
                    checked={selectedServices.includes(service.id)}
                    onCheckedChange={() => toggleSelect(service.id)}
                  />
                </TableCell>
                <TableCell className="font-medium">{service.name}</TableCell>
                <TableCell className="text-muted-foreground">{service.domain}</TableCell>
                <TableCell>{service.category}</TableCell>
                <TableCell>
                  <RiskBadge level={service.riskLevel} />
                </TableCell>
                <TableCell>
                  <StatusBadge status={service.status} />
                </TableCell>
                <TableCell className="text-muted-foreground">{service.firstSeen}</TableCell>
                <TableCell className="text-muted-foreground">{service.lastSeen}</TableCell>
                <TableCell>
                  <div className="flex justify-end gap-1">
                    <Button size="sm" variant="ghost" onClick={() => handleViewDetails(service)}>
                      <Eye className="h-4 w-4" />
                    </Button>
                    <Button size="sm" variant="ghost" onClick={() => handleApprove(service.id)}>
                      <CheckCircle className="h-4 w-4" />
                    </Button>
                    <Button size="sm" variant="ghost" onClick={() => handleBlock(service.id)}>
                      <XCircle className="h-4 w-4" />
                    </Button>
                    <Button size="sm" variant="ghost" onClick={() => handleDelete(service.id)}>
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <Pagination>
          <PaginationContent>
            <PaginationItem>
              <PaginationPrevious 
                onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                className={currentPage === 1 ? "pointer-events-none opacity-50" : "cursor-pointer"}
              />
            </PaginationItem>
            {[...Array(Math.min(5, totalPages))].map((_, i) => (
              <PaginationItem key={i}>
                <PaginationLink
                  onClick={() => setCurrentPage(i + 1)}
                  isActive={currentPage === i + 1}
                  className="cursor-pointer"
                >
                  {i + 1}
                </PaginationLink>
              </PaginationItem>
            ))}
            {totalPages > 5 && <PaginationEllipsis />}
            <PaginationItem>
              <PaginationNext
                onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                className={currentPage === totalPages ? "pointer-events-none opacity-50" : "cursor-pointer"}
              />
            </PaginationItem>
          </PaginationContent>
        </Pagination>
      )}

      {/* Service Details Drawer */}
      <ServiceDetailsDrawer
        service={selectedService}
        open={drawerOpen}
        onOpenChange={setDrawerOpen}
        onApprove={handleApprove}
        onBlock={handleBlock}
        onDelete={handleDelete}
      />
    </div>
  );
}
