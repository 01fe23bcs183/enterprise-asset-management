import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { Progress } from '@/components/ui/progress'
import { Textarea } from '@/components/ui/textarea'
import { 
  Plus, 
  Pencil, 
  Trash2, 
  Play, 
  RefreshCw, 
  Package, 
  Calculator, 
  Activity, 
  AlertTriangle,
  CheckCircle,
  Building2,
  Laptop,
  Car,
  Wrench,
  Save,
  X,
  FileText,
  Shield,
  Bell,
  AlertCircle,
  CheckCircle2,
  XCircle,
  ClipboardList
} from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const COMPANY_NAME = import.meta.env.VITE_COMPANY_NAME || "Jeevan's Company"

interface Asset {
  id: string
  asset_tag: string
  name: string
  description: string
  category_id: string
  status: string
  lifecycle_status?: string
  condition?: string
  impairment?: string
  maintenance_state?: string
  purchase_cost: string
  currency: string
  salvage_value: string
  acquisition_date: string
  commissioning_date: string
  warranty_end_date: string
  useful_life_months: number
  location: string
  department: string
  custodian: string
  current_book_value: number | null
  expected_eol_date: string | null
  remaining_life_days: number | null
  health_score: number | null
  last_service_date?: string | null
  next_service_due?: string | null
}

interface WorkOrder {
  id: string
  work_order_number: string
  asset_id: string
  title: string
  description: string
  maintenance_type: string
  priority: string
  status: string
  assigned_to?: string
  vendor_name?: string
  estimated_hours?: string
  estimated_cost?: string
  due_date?: string
  created_at: string
}

interface ServiceRecord {
  id: string
  asset_id: string
  service_type: string
  service_date: string
  description: string
  work_performed: string
  vendor_name?: string
  technician_name?: string
  total_cost: string
  condition_before?: string
  condition_after?: string
}

interface Contract {
  id: string
  asset_id: string
  contract_type: string
  contract_number: string
  provider_name: string
  start_date: string
  end_date: string
  coverage_details?: string
  cost: string
  is_active: boolean
  days_until_expiry?: number
  is_expired?: boolean
}

interface MaintenanceSummary {
  total_schedules: number
  overdue_count: number
  due_soon_count: number
  in_progress_count: number
  open_work_orders: number
  high_priority_work_orders: number
  total_service_cost_ytd: string
  total_downtime_hours_ytd: string
}

interface Alert {
  alert_type: string
  severity: string
  asset_id: string
  asset_tag: string
  asset_name: string
  message: string
}

interface Category {
  id: string
  name: string
  code: string
  asset_type: string
  default_useful_life_months: number
  default_depreciation_method: string
}

interface EngineResult {
  run_id: string
  status: string
  summary: {
    total_assets: number
    processed: number
    errors: number
    success_rate: string
    duration_seconds: number
    total_book_value: number
    avg_book_value: number
    avg_health_score: number
    critical_health_count: number
    avg_remaining_life_days: number
    eol_within_180_days: number
  }
  sample_results: Array<{
    asset_id: string
    asset_tag: string
    status: string
    net_book_value: number
    remaining_life_days: number
    health_score: number
  }>
}

const emptyAsset = {
  asset_tag: '',
  name: '',
  description: '',
  category_id: '',
  status: 'active',
  lifecycle_status: 'active',
  condition: 'good',
  impairment: 'none',
  purchase_cost: '',
  currency: 'INR',
  salvage_value: '',
  acquisition_date: '',
  commissioning_date: '',
  warranty_end_date: '',
  useful_life_months: 36,
  location: '',
  department: '',
  custodian: ''
}

const emptyWorkOrder = {
  asset_id: '',
  title: '',
  description: '',
  maintenance_type: 'corrective',
  priority: 'medium',
  assigned_to: '',
  vendor_name: '',
  estimated_hours: '',
  estimated_cost: '',
  due_date: ''
}

function App() {
  const [assets, setAssets] = useState<Asset[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [engineResult, setEngineResult] = useState<EngineResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [engineRunning, setEngineRunning] = useState(false)
  const [activeTab, setActiveTab] = useState('dashboard')
  
  // Maintenance state
  const [workOrders, setWorkOrders] = useState<WorkOrder[]>([])
  const [serviceRecords, setServiceRecords] = useState<ServiceRecord[]>([])
  const [contracts, setContracts] = useState<Contract[]>([])
  const [_maintenanceSummary, setMaintenanceSummary] = useState<MaintenanceSummary | null>(null)
  const [alerts, setAlerts] = useState<Alert[]>([])
  
  // Form state
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false)
  const [isEditDialogOpen, setIsEditDialogOpen] = useState(false)
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false)
  const [isWorkOrderDialogOpen, setIsWorkOrderDialogOpen] = useState(false)
  const [formData, setFormData] = useState(emptyAsset)
  const [workOrderFormData, setWorkOrderFormData] = useState(emptyWorkOrder)
  const [editingAsset, setEditingAsset] = useState<Asset | null>(null)
  const [deletingAsset, setDeletingAsset] = useState<Asset | null>(null)
  const [formError, setFormError] = useState('')

  useEffect(() => {
    fetchAssets()
    fetchCategories()
    fetchMaintenanceData()
  }, [])

  const fetchAssets = async () => {
    setLoading(true)
    try {
      const response = await fetch(`${API_URL}/api/assets`)
      const data = await response.json()
      setAssets(data.items || [])
    } catch (error) {
      console.error('Error fetching assets:', error)
    } finally {
      setLoading(false)
    }
  }

    const fetchCategories = async () => {
      try {
        const response = await fetch(`${API_URL}/api/categories`)
        const data = await response.json()
        setCategories(data || [])
      } catch (error) {
        console.error('Error fetching categories:', error)
      }
    }

    const fetchMaintenanceData = async () => {
      try {
        const [summaryRes, workOrdersRes, serviceRecordsRes, contractsRes, alertsRes] = await Promise.all([
          fetch(`${API_URL}/api/maintenance/summary`),
          fetch(`${API_URL}/api/maintenance/work-orders`),
          fetch(`${API_URL}/api/maintenance/service-records`),
          fetch(`${API_URL}/api/maintenance/contracts`),
          fetch(`${API_URL}/api/maintenance/alerts`)
        ])
      
        const [summary, workOrdersData, serviceRecordsData, contractsData, alertsData] = await Promise.all([
          summaryRes.json(),
          workOrdersRes.json(),
          serviceRecordsRes.json(),
          contractsRes.json(),
          alertsRes.json()
        ])
      
        setMaintenanceSummary(summary)
        setWorkOrders(workOrdersData)
        setServiceRecords(serviceRecordsData)
        setContracts(contractsData)
        setAlerts(alertsData)
      } catch (error) {
        console.error('Error fetching maintenance data:', error)
      }
    }

    const runEngine = async () => {
    setEngineRunning(true)
    try {
      const response = await fetch(`${API_URL}/api/engine/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      })
      const data = await response.json()
      setEngineResult(data)
      await fetchAssets()
    } catch (error) {
      console.error('Error running engine:', error)
    } finally {
      setEngineRunning(false)
    }
  }

  const createAsset = async () => {
    setFormError('')
    if (!formData.asset_tag || !formData.name || !formData.category_id || !formData.purchase_cost) {
      setFormError('Please fill in all required fields (Asset Tag, Name, Category, Purchase Cost)')
      return
    }
    try {
      const response = await fetch(`${API_URL}/api/assets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      })
      if (response.ok) {
        await fetchAssets()
        setIsAddDialogOpen(false)
        setFormData(emptyAsset)
      } else {
        const error = await response.json()
        setFormError(error.detail || 'Failed to create asset')
      }
    } catch (error) {
      setFormError('Network error. Please try again.')
    }
  }

  const updateAsset = async () => {
    if (!editingAsset) return
    setFormError('')
    try {
      const response = await fetch(`${API_URL}/api/assets/${editingAsset.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      })
      if (response.ok) {
        await fetchAssets()
        setIsEditDialogOpen(false)
        setEditingAsset(null)
        setFormData(emptyAsset)
      } else {
        const error = await response.json()
        setFormError(error.detail || 'Failed to update asset')
      }
    } catch (error) {
      setFormError('Network error. Please try again.')
    }
  }

    const deleteAsset = async () => {
      if (!deletingAsset) return
      try {
        const response = await fetch(`${API_URL}/api/assets/${deletingAsset.id}`, {
          method: 'DELETE'
        })
        if (response.ok) {
          await fetchAssets()
          setIsDeleteDialogOpen(false)
          setDeletingAsset(null)
        }
      } catch (error) {
        console.error('Error deleting asset:', error)
      }
    }

    const createWorkOrder = async () => {
      setFormError('')
      if (!workOrderFormData.asset_id || !workOrderFormData.title) {
        setFormError('Please fill in all required fields (Asset, Title)')
        return
      }
      try {
        const response = await fetch(`${API_URL}/api/maintenance/work-orders`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(workOrderFormData)
        })
        if (response.ok) {
          await fetchMaintenanceData()
          setIsWorkOrderDialogOpen(false)
          setWorkOrderFormData(emptyWorkOrder)
        } else {
          const error = await response.json()
          setFormError(error.detail || 'Failed to create work order')
        }
      } catch (error) {
        setFormError('Network error. Please try again.')
      }
    }

    const completeWorkOrder = async (workOrderId: string) => {
      try {
        const response = await fetch(`${API_URL}/api/maintenance/work-orders/${workOrderId}/complete`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            actual_hours: '2',
            actual_cost: '5000',
            completion_notes: 'Work completed successfully'
          })
        })
        if (response.ok) {
          await fetchMaintenanceData()
          await fetchAssets()
        }
      } catch (error) {
        console.error('Error completing work order:', error)
      }
    }

      const openEditDialog = (asset: Asset) => {
      setEditingAsset(asset)
      setFormData({
        asset_tag: asset.asset_tag,
        name: asset.name,
        description: asset.description || '',
        category_id: asset.category_id,
        status: asset.status,
        lifecycle_status: asset.lifecycle_status || 'active',
        condition: asset.condition || 'good',
        impairment: asset.impairment || 'none',
        purchase_cost: asset.purchase_cost,
        currency: asset.currency,
        salvage_value: asset.salvage_value,
        acquisition_date: asset.acquisition_date,
        commissioning_date: asset.commissioning_date,
        warranty_end_date: asset.warranty_end_date || '',
        useful_life_months: asset.useful_life_months,
        location: asset.location,
        department: asset.department,
        custodian: asset.custodian || ''
      })
      setFormError('')
      setIsEditDialogOpen(true)
    }

  const openDeleteDialog = (asset: Asset) => {
    setDeletingAsset(asset)
    setIsDeleteDialogOpen(true)
  }

  const getHealthColor = (score: number | null) => {
    if (score === null) return 'bg-gray-200'
    if (score >= 80) return 'bg-green-500'
    if (score >= 60) return 'bg-yellow-500'
    if (score >= 40) return 'bg-orange-500'
    return 'bg-red-500'
  }

  const getHealthStatus = (score: number | null) => {
    if (score === null) return 'Unknown'
    if (score >= 80) return 'Excellent'
    if (score >= 60) return 'Good'
    if (score >= 40) return 'Fair'
    if (score >= 20) return 'Poor'
    return 'Critical'
  }

  const getCategoryIcon = (categoryId: string) => {
    if (categoryId.includes('laptop') || categoryId.includes('server')) return <Laptop className="h-4 w-4" />
    if (categoryId.includes('vehicle')) return <Car className="h-4 w-4" />
    if (categoryId.includes('hvac') || categoryId.includes('equip')) return <Wrench className="h-4 w-4" />
    return <Package className="h-4 w-4" />
  }

    const formatCurrency = (value: number | string | null) => {
      if (value === null) return '—'
      const num = typeof value === 'string' ? parseFloat(value) : value
      return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(num)
    }

    const formatDate = (dateStr: string | null | undefined) => {
      if (!dateStr) return '—'
      return new Date(dateStr).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })
    }

    const getConditionBadge = (condition: string | undefined) => {
      const colors: Record<string, string> = {
        excellent: 'bg-green-500',
        good: 'bg-blue-500',
        fair: 'bg-yellow-500',
        poor: 'bg-orange-500',
        critical: 'bg-red-500',
        non_functional: 'bg-gray-700'
      }
      return colors[condition || 'good'] || 'bg-gray-500'
    }

        const getPriorityBadge= (priority: string) => {
      const colors: Record<string, string> = {
        low: 'bg-gray-500',
        medium: 'bg-blue-500',
        high: 'bg-orange-500',
        critical: 'bg-red-500'
      }
      return colors[priority] || 'bg-gray-500'
    }

    const getStatusBadge = (status: string) => {
      const colors: Record<string, string> = {
        open: 'bg-blue-500',
        in_progress: 'bg-yellow-500',
        completed: 'bg-green-500',
        cancelled: 'bg-gray-500'
      }
      return colors[status] || 'bg-gray-500'
    }

    const getAlertIcon = (severity: string) => {
      switch (severity) {
        case 'critical': return <XCircle className="h-5 w-5 text-red-500" />
        case 'high': return <AlertCircle className="h-5 w-5 text-orange-500" />
        case 'medium': return <AlertTriangle className="h-5 w-5 text-yellow-500" />
        default: return <Bell className="h-5 w-5 text-blue-500" />
      }
    }

          const totalBookValue = assets.reduce((sum, a) => sum + (a.current_book_value || 0), 0)
        const totalPurchaseValue = assets.reduce((sum, a) => sum + parseFloat(a.purchase_cost || '0'), 0)
        const avgHealthScore = assets.filter(a => a.health_score !== null).reduce((sum, a, _, arr) => sum + (a.health_score || 0) / arr.length, 0)
                const criticalAssets = assets.filter(a => a.health_score !== null && a.health_score < 30).length
                const eolSoonAssets = assets.filter(a => a.remaining_life_days !== null && a.remaining_life_days < 180).length

  const AssetForm = ({ onSubmit, submitLabel }: { onSubmit: () => void, submitLabel: string }) => (
    <div className="grid gap-4 py-4">
      {formError && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-2 rounded-md text-sm">
          {formError}
        </div>
      )}
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="asset_tag">Asset Tag *</Label>
          <Input
            id="asset_tag"
            value={formData.asset_tag}
            onChange={(e) => setFormData({ ...formData, asset_tag: e.target.value })}
            placeholder="e.g., LAP-001"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="name">Name *</Label>
          <Input
            id="name"
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            placeholder="e.g., Dell Latitude 5520"
          />
        </div>
      </div>
      <div className="space-y-2">
        <Label htmlFor="description">Description</Label>
        <Input
          id="description"
          value={formData.description}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          placeholder="Optional description"
        />
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="category_id">Category *</Label>
          <Select value={formData.category_id} onValueChange={(value) => setFormData({ ...formData, category_id: value })}>
            <SelectTrigger>
              <SelectValue placeholder="Select category" />
            </SelectTrigger>
            <SelectContent>
              {categories.map(cat => (
                <SelectItem key={cat.id} value={cat.id}>{cat.name}</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
              <div className="space-y-2">
                <Label htmlFor="lifecycle_status">Lifecycle Status</Label>
                <Select value={formData.lifecycle_status} onValueChange={(value) => setFormData({ ...formData, lifecycle_status: value })}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="pending">Pending</SelectItem>
                    <SelectItem value="active">Active</SelectItem>
                    <SelectItem value="in_service">In Service</SelectItem>
                    <SelectItem value="under_repair">Under Repair</SelectItem>
                    <SelectItem value="standby">Standby</SelectItem>
                    <SelectItem value="retired">Retired</SelectItem>
                    <SelectItem value="disposed">Disposed</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="condition">Condition</Label>
                <Select value={formData.condition} onValueChange={(value) => setFormData({ ...formData, condition: value })}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="excellent">Excellent</SelectItem>
                    <SelectItem value="good">Good</SelectItem>
                    <SelectItem value="fair">Fair</SelectItem>
                    <SelectItem value="poor">Poor</SelectItem>
                    <SelectItem value="critical">Critical</SelectItem>
                    <SelectItem value="non_functional">Non-Functional</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="impairment">Impairment</Label>
                <Select value={formData.impairment} onValueChange={(value) => setFormData({ ...formData, impairment: value })}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="none">None</SelectItem>
                    <SelectItem value="damaged">Damaged</SelectItem>
                    <SelectItem value="corrupted">Corrupted</SelectItem>
                    <SelectItem value="lost">Lost</SelectItem>
                    <SelectItem value="stolen">Stolen</SelectItem>
                    <SelectItem value="obsolete">Obsolete</SelectItem>
                    <SelectItem value="write_off">Write Off</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-4">
        <div className="space-y-2">
          <Label htmlFor="purchase_cost">Purchase Cost (INR) *</Label>
          <Input
            id="purchase_cost"
            type="number"
            value={formData.purchase_cost}
            onChange={(e) => setFormData({ ...formData, purchase_cost: e.target.value })}
            placeholder="e.g., 85000"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="salvage_value">Salvage Value (INR)</Label>
          <Input
            id="salvage_value"
            type="number"
            value={formData.salvage_value}
            onChange={(e) => setFormData({ ...formData, salvage_value: e.target.value })}
            placeholder="e.g., 5000"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="useful_life_months">Useful Life (Months)</Label>
          <Input
            id="useful_life_months"
            type="number"
            value={formData.useful_life_months}
            onChange={(e) => setFormData({ ...formData, useful_life_months: parseInt(e.target.value) || 36 })}
          />
        </div>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <div className="space-y-2">
          <Label htmlFor="acquisition_date">Acquisition Date</Label>
          <Input
            id="acquisition_date"
            type="date"
            value={formData.acquisition_date}
            onChange={(e) => setFormData({ ...formData, acquisition_date: e.target.value })}
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="commissioning_date">Commissioning Date</Label>
          <Input
            id="commissioning_date"
            type="date"
            value={formData.commissioning_date}
            onChange={(e) => setFormData({ ...formData, commissioning_date: e.target.value })}
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="warranty_end_date">Warranty End Date</Label>
          <Input
            id="warranty_end_date"
            type="date"
            value={formData.warranty_end_date}
            onChange={(e) => setFormData({ ...formData, warranty_end_date: e.target.value })}
          />
        </div>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <div className="space-y-2">
          <Label htmlFor="location">Location</Label>
          <Input
            id="location"
            value={formData.location}
            onChange={(e) => setFormData({ ...formData, location: e.target.value })}
            placeholder="e.g., Mumbai Office"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="department">Department</Label>
          <Input
            id="department"
            value={formData.department}
            onChange={(e) => setFormData({ ...formData, department: e.target.value })}
            placeholder="e.g., Engineering"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="custodian">Custodian</Label>
          <Input
            id="custodian"
            value={formData.custodian}
            onChange={(e) => setFormData({ ...formData, custodian: e.target.value })}
            placeholder="e.g., John Doe"
          />
        </div>
      </div>
      <DialogFooter>
        <Button variant="outline" onClick={() => {
          setIsAddDialogOpen(false)
          setIsEditDialogOpen(false)
          setFormData(emptyAsset)
          setFormError('')
        }}>
          <X className="h-4 w-4 mr-2" />
          Cancel
        </Button>
        <Button onClick={onSubmit} className="bg-blue-600 hover:bg-blue-700">
          <Save className="h-4 w-4 mr-2" />
          {submitLabel}
        </Button>
      </DialogFooter>
    </div>
  )

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 shadow-sm">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-blue-600 p-2 rounded-lg">
              <Building2 className="h-8 w-8 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">{COMPANY_NAME}</h1>
              <p className="text-sm text-gray-500">Asset Management Admin Portal</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="outline" onClick={fetchAssets} disabled={loading}>
              <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
            <Button onClick={runEngine} disabled={engineRunning} className="bg-green-600 hover:bg-green-700">
              <Play className={`h-4 w-4 mr-2 ${engineRunning ? 'animate-pulse' : ''}`} />
              {engineRunning ? 'Running...' : 'Run Engine'}
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="p-6">
        <Tabs value={activeTab} onValueChange={setActiveTab}>
                    <TabsList className="mb-6 bg-white shadow-sm">
                      <TabsTrigger value="dashboard">Dashboard</TabsTrigger>
                      <TabsTrigger value="assets">Assets</TabsTrigger>
                      <TabsTrigger value="maintenance">Maintenance</TabsTrigger>
                      <TabsTrigger value="service">Service History</TabsTrigger>
                      <TabsTrigger value="contracts">Contracts</TabsTrigger>
                      <TabsTrigger value="alerts">Alerts</TabsTrigger>
                      <TabsTrigger value="categories">Categories</TabsTrigger>
                      <TabsTrigger value="engine">Engine</TabsTrigger>
                    </TabsList>

          {/* Dashboard Tab */}
          <TabsContent value="dashboard">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
              <Card className="bg-white shadow-sm">
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Total Assets</CardTitle>
                  <Package className="h-4 w-4 text-blue-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{assets.length}</div>
                  <p className="text-xs text-gray-500">{categories.length} categories</p>
                </CardContent>
              </Card>

              <Card className="bg-white shadow-sm">
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Total Purchase Value</CardTitle>
                  <Calculator className="h-4 w-4 text-purple-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{formatCurrency(totalPurchaseValue)}</div>
                  <p className="text-xs text-gray-500">Original cost</p>
                </CardContent>
              </Card>

              <Card className="bg-white shadow-sm">
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Current Book Value</CardTitle>
                  <Calculator className="h-4 w-4 text-green-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{formatCurrency(totalBookValue)}</div>
                  <p className="text-xs text-gray-500">After depreciation</p>
                </CardContent>
              </Card>

              <Card className="bg-white shadow-sm">
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Avg Health Score</CardTitle>
                  <Activity className="h-4 w-4 text-yellow-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{avgHealthScore > 0 ? avgHealthScore.toFixed(1) : '—'}</div>
                  <Progress value={avgHealthScore} className="mt-2" />
                </CardContent>
              </Card>
            </div>

            {/* Quick Actions */}
            <Card className="mb-6 bg-white shadow-sm">
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
                <CardDescription>Common administrative tasks</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4">
                  <Dialog open={isAddDialogOpen} onOpenChange={setIsAddDialogOpen}>
                    <DialogTrigger asChild>
                      <Button className="bg-blue-600 hover:bg-blue-700" onClick={() => {
                        setFormData(emptyAsset)
                        setFormError('')
                      }}>
                        <Plus className="h-4 w-4 mr-2" />
                        Add New Asset
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-2xl">
                      <DialogHeader>
                        <DialogTitle>Add New Asset</DialogTitle>
                        <DialogDescription>
                          Enter the details for the new asset. Fields marked with * are required.
                        </DialogDescription>
                      </DialogHeader>
                      <AssetForm onSubmit={createAsset} submitLabel="Create Asset" />
                    </DialogContent>
                  </Dialog>
                  <Button variant="outline" onClick={runEngine} disabled={engineRunning}>
                    <Play className="h-4 w-4 mr-2" />
                    Run Lifespan Engine
                  </Button>
                  <Button variant="outline" onClick={fetchAssets}>
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Refresh Data
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* Alerts */}
            {(criticalAssets > 0 || eolSoonAssets > 0) && (
              <Card className="mb-6 bg-white shadow-sm border-l-4 border-l-red-500">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <AlertTriangle className="h-5 w-5 text-red-500" />
                    Attention Required
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {criticalAssets > 0 && (
                      <div className="flex items-center gap-2 text-red-600">
                        <Badge variant="destructive">{criticalAssets}</Badge>
                        <span>assets with critical health scores (below 30%)</span>
                      </div>
                    )}
                    {eolSoonAssets > 0 && (
                      <div className="flex items-center gap-2 text-orange-600">
                        <Badge className="bg-orange-500">{eolSoonAssets}</Badge>
                        <span>assets approaching end of life (within 180 days)</span>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Asset Health Overview */}
            <Card className="bg-white shadow-sm">
              <CardHeader>
                <CardTitle>Asset Health Overview</CardTitle>
                <CardDescription>Health status of all assets for {COMPANY_NAME}</CardDescription>
              </CardHeader>
              <CardContent>
                {assets.length > 0 ? (
                  <div className="space-y-4">
                    {assets.map(asset => (
                      <div key={asset.id} className="flex items-center gap-4">
                        <div className="flex items-center gap-2 w-48">
                          {getCategoryIcon(asset.category_id)}
                          <span className="font-medium truncate">{asset.asset_tag}</span>
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center gap-2">
                            <Progress value={asset.health_score || 0} className="flex-1" />
                            <span className="text-sm font-medium w-12">
                              {asset.health_score !== null && asset.health_score !== undefined 
                                ? `${Number(asset.health_score).toFixed(0)}%` 
                                : '—'}
                            </span>
                          </div>
                        </div>
                        <Badge className={`${getHealthColor(asset.health_score)} text-white`}>
                          {getHealthStatus(asset.health_score)}
                        </Badge>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8 text-gray-500">
                    <Package className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                    <p>No assets yet. Click "Add New Asset" to get started.</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Manage Assets Tab */}
          <TabsContent value="assets">
            <Card className="bg-white shadow-sm">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Asset Inventory</CardTitle>
                    <CardDescription>Manage all assets for {COMPANY_NAME}</CardDescription>
                  </div>
                  <Dialog open={isAddDialogOpen} onOpenChange={setIsAddDialogOpen}>
                    <DialogTrigger asChild>
                      <Button className="bg-blue-600 hover:bg-blue-700" onClick={() => {
                        setFormData(emptyAsset)
                        setFormError('')
                      }}>
                        <Plus className="h-4 w-4 mr-2" />
                        Add Asset
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-2xl">
                      <DialogHeader>
                        <DialogTitle>Add New Asset</DialogTitle>
                        <DialogDescription>
                          Enter the details for the new asset. Fields marked with * are required.
                        </DialogDescription>
                      </DialogHeader>
                      <AssetForm onSubmit={createAsset} submitLabel="Create Asset" />
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>
              <CardContent>
                {assets.length > 0 ? (
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Asset Tag</TableHead>
                        <TableHead>Name</TableHead>
                        <TableHead>Category</TableHead>
                        <TableHead>Location</TableHead>
                        <TableHead>Purchase Cost</TableHead>
                        <TableHead>Book Value</TableHead>
                        <TableHead>Health</TableHead>
                        <TableHead>Status</TableHead>
                        <TableHead className="text-right">Actions</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {assets.map(asset => (
                        <TableRow key={asset.id}>
                          <TableCell className="font-medium">
                            <div className="flex items-center gap-2">
                              {getCategoryIcon(asset.category_id)}
                              {asset.asset_tag}
                            </div>
                          </TableCell>
                          <TableCell>{asset.name}</TableCell>
                          <TableCell>
                            <Badge variant="outline">
                              {categories.find(c => c.id === asset.category_id)?.name || asset.category_id}
                            </Badge>
                          </TableCell>
                          <TableCell>{asset.location}</TableCell>
                          <TableCell>{formatCurrency(asset.purchase_cost)}</TableCell>
                          <TableCell>{formatCurrency(asset.current_book_value)}</TableCell>
                          <TableCell>
                            {asset.health_score !== null && asset.health_score !== undefined ? (
                              <Badge className={`${getHealthColor(asset.health_score)} text-white`}>
                                {Number(asset.health_score).toFixed(0)}%
                              </Badge>
                            ) : '—'}
                          </TableCell>
                          <TableCell>
                            <Badge variant={asset.status === 'active' ? 'default' : 'secondary'}>
                              {asset.status}
                            </Badge>
                          </TableCell>
                          <TableCell className="text-right">
                            <div className="flex justify-end gap-2">
                              <Button variant="ghost" size="sm" onClick={() => openEditDialog(asset)}>
                                <Pencil className="h-4 w-4" />
                              </Button>
                              <Button variant="ghost" size="sm" className="text-red-600 hover:text-red-700" onClick={() => openDeleteDialog(asset)}>
                                <Trash2 className="h-4 w-4" />
                              </Button>
                            </div>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                ) : (
                  <div className="text-center py-12 text-gray-500">
                    <Package className="h-16 w-16 mx-auto mb-4 text-gray-300" />
                    <p className="text-lg font-medium mb-2">No assets yet</p>
                    <p className="mb-4">Get started by adding your first asset</p>
                    <Button className="bg-blue-600 hover:bg-blue-700" onClick={() => setIsAddDialogOpen(true)}>
                      <Plus className="h-4 w-4 mr-2" />
                      Add Your First Asset
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Edit Dialog */}
            <Dialog open={isEditDialogOpen} onOpenChange={setIsEditDialogOpen}>
              <DialogContent className="max-w-2xl">
                <DialogHeader>
                  <DialogTitle>Edit Asset: {editingAsset?.asset_tag}</DialogTitle>
                  <DialogDescription>
                    Update the asset details below.
                  </DialogDescription>
                </DialogHeader>
                <AssetForm onSubmit={updateAsset} submitLabel="Save Changes" />
              </DialogContent>
            </Dialog>

            {/* Delete Confirmation Dialog */}
            <Dialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Delete Asset</DialogTitle>
                  <DialogDescription>
                    Are you sure you want to delete <strong>{deletingAsset?.asset_tag}</strong> ({deletingAsset?.name})? This action cannot be undone.
                  </DialogDescription>
                </DialogHeader>
                <DialogFooter>
                  <Button variant="outline" onClick={() => setIsDeleteDialogOpen(false)}>
                    Cancel
                  </Button>
                  <Button variant="destructive" onClick={deleteAsset}>
                    <Trash2 className="h-4 w-4 mr-2" />
                    Delete Asset
                  </Button>
                </DialogFooter>
              </DialogContent>
                      </Dialog>
                    </TabsContent>

                    {/* Maintenance Tab */}
                    <TabsContent value="maintenance">
                      <Card className="bg-white shadow-sm">
                        <CardHeader>
                          <div className="flex items-center justify-between">
                            <div>
                              <CardTitle>Work Orders</CardTitle>
                              <CardDescription>Manage maintenance work orders</CardDescription>
                            </div>
                            <Dialog open={isWorkOrderDialogOpen} onOpenChange={setIsWorkOrderDialogOpen}>
                              <DialogTrigger asChild>
                                <Button className="bg-blue-600 hover:bg-blue-700" onClick={() => { setWorkOrderFormData(emptyWorkOrder); setFormError(''); }}>
                                  <Plus className="h-4 w-4 mr-2" />New Work Order
                                </Button>
                              </DialogTrigger>
                              <DialogContent className="max-w-xl">
                                <DialogHeader>
                                  <DialogTitle>Create Work Order</DialogTitle>
                                  <DialogDescription>Create a new maintenance work order for an asset.</DialogDescription>
                                </DialogHeader>
                                <div className="grid gap-4 py-4">
                                  {formError && (<div className="bg-red-50 border border-red-200 text-red-700 px-4 py-2 rounded-md text-sm">{formError}</div>)}
                                  <div className="space-y-2">
                                    <Label htmlFor="wo_asset">Asset *</Label>
                                    <Select value={workOrderFormData.asset_id} onValueChange={(value) => setWorkOrderFormData({ ...workOrderFormData, asset_id: value })}>
                                      <SelectTrigger><SelectValue placeholder="Select asset" /></SelectTrigger>
                                      <SelectContent>
                                        {assets.map(asset => (<SelectItem key={asset.id} value={asset.id}>{asset.asset_tag} - {asset.name}</SelectItem>))}
                                      </SelectContent>
                                    </Select>
                                  </div>
                                  <div className="space-y-2">
                                    <Label htmlFor="wo_title">Title *</Label>
                                    <Input id="wo_title" value={workOrderFormData.title} onChange={(e) => setWorkOrderFormData({ ...workOrderFormData, title: e.target.value })} placeholder="e.g., Quarterly maintenance" />
                                  </div>
                                  <div className="space-y-2">
                                    <Label htmlFor="wo_description">Description</Label>
                                    <Textarea id="wo_description" value={workOrderFormData.description} onChange={(e) => setWorkOrderFormData({ ...workOrderFormData, description: e.target.value })} placeholder="Describe the work to be done" />
                                  </div>
                                  <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-2">
                                      <Label htmlFor="wo_type">Maintenance Type</Label>
                                      <Select value={workOrderFormData.maintenance_type} onValueChange={(value) => setWorkOrderFormData({ ...workOrderFormData, maintenance_type: value })}>
                                        <SelectTrigger><SelectValue /></SelectTrigger>
                                        <SelectContent>
                                          <SelectItem value="preventive">Preventive</SelectItem>
                                          <SelectItem value="corrective">Corrective</SelectItem>
                                          <SelectItem value="predictive">Predictive</SelectItem>
                                          <SelectItem value="emergency">Emergency</SelectItem>
                                        </SelectContent>
                                      </Select>
                                    </div>
                                    <div className="space-y-2">
                                      <Label htmlFor="wo_priority">Priority</Label>
                                      <Select value={workOrderFormData.priority} onValueChange={(value) => setWorkOrderFormData({ ...workOrderFormData, priority: value })}>
                                        <SelectTrigger><SelectValue /></SelectTrigger>
                                        <SelectContent>
                                          <SelectItem value="low">Low</SelectItem>
                                          <SelectItem value="medium">Medium</SelectItem>
                                          <SelectItem value="high">High</SelectItem>
                                          <SelectItem value="critical">Critical</SelectItem>
                                        </SelectContent>
                                      </Select>
                                    </div>
                                  </div>
                                  <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-2">
                                      <Label htmlFor="wo_assigned">Assigned To</Label>
                                      <Input id="wo_assigned" value={workOrderFormData.assigned_to} onChange={(e) => setWorkOrderFormData({ ...workOrderFormData, assigned_to: e.target.value })} placeholder="e.g., IT Support Team" />
                                    </div>
                                    <div className="space-y-2">
                                      <Label htmlFor="wo_due">Due Date</Label>
                                      <Input id="wo_due" type="date" value={workOrderFormData.due_date} onChange={(e) => setWorkOrderFormData({ ...workOrderFormData, due_date: e.target.value })} />
                                    </div>
                                  </div>
                                  <DialogFooter>
                                    <Button variant="outline" onClick={() => { setIsWorkOrderDialogOpen(false); setWorkOrderFormData(emptyWorkOrder); setFormError(''); }}>
                                      <X className="h-4 w-4 mr-2" />Cancel
                                    </Button>
                                    <Button onClick={createWorkOrder} className="bg-blue-600 hover:bg-blue-700">
                                      <Save className="h-4 w-4 mr-2" />Create Work Order
                                    </Button>
                                  </DialogFooter>
                                </div>
                              </DialogContent>
                            </Dialog>
                          </div>
                        </CardHeader>
                        <CardContent>
                          {workOrders.length > 0 ? (
                            <Table>
                              <TableHeader>
                                <TableRow>
                                  <TableHead>WO #</TableHead>
                                  <TableHead>Asset</TableHead>
                                  <TableHead>Title</TableHead>
                                  <TableHead>Type</TableHead>
                                  <TableHead>Priority</TableHead>
                                  <TableHead>Status</TableHead>
                                  <TableHead>Due Date</TableHead>
                                  <TableHead className="text-right">Actions</TableHead>
                                </TableRow>
                              </TableHeader>
                              <TableBody>
                                {workOrders.map(wo => {
                                  const asset = assets.find(a => a.id === wo.asset_id)
                                  return (
                                    <TableRow key={wo.id}>
                                      <TableCell className="font-medium">{wo.work_order_number}</TableCell>
                                      <TableCell>{asset?.asset_tag || wo.asset_id}</TableCell>
                                      <TableCell>{wo.title}</TableCell>
                                      <TableCell><Badge variant="outline">{wo.maintenance_type}</Badge></TableCell>
                                      <TableCell><Badge className={`${getPriorityBadge(wo.priority)} text-white`}>{wo.priority}</Badge></TableCell>
                                      <TableCell><Badge className={`${getStatusBadge(wo.status)} text-white`}>{wo.status}</Badge></TableCell>
                                      <TableCell>{wo.due_date ? formatDate(wo.due_date) : '—'}</TableCell>
                                      <TableCell className="text-right">
                                        {wo.status === 'open' && (<Button variant="outline" size="sm" onClick={() => completeWorkOrder(wo.id)}><CheckCircle2 className="h-4 w-4 mr-1" />Complete</Button>)}
                                      </TableCell>
                                    </TableRow>
                                  )
                                })}
                              </TableBody>
                            </Table>
                          ) : (
                            <div className="text-center py-12 text-gray-500">
                              <ClipboardList className="h-16 w-16 mx-auto mb-4 text-gray-300" />
                              <p className="text-lg font-medium mb-2">No work orders</p>
                              <p>Create a work order to track maintenance tasks</p>
                            </div>
                          )}
                        </CardContent>
                      </Card>
                    </TabsContent>

                    {/* Service History Tab */}
                    <TabsContent value="service">
                      <Card className="bg-white shadow-sm">
                        <CardHeader>
                          <CardTitle>Service History</CardTitle>
                          <CardDescription>Complete service and maintenance records</CardDescription>
                        </CardHeader>
                        <CardContent>
                          {serviceRecords.length > 0 ? (
                            <Table>
                              <TableHeader>
                                <TableRow>
                                  <TableHead>Date</TableHead>
                                  <TableHead>Asset</TableHead>
                                  <TableHead>Service Type</TableHead>
                                  <TableHead>Description</TableHead>
                                  <TableHead>Vendor</TableHead>
                                  <TableHead>Cost</TableHead>
                                  <TableHead>Condition</TableHead>
                                </TableRow>
                              </TableHeader>
                              <TableBody>
                                {serviceRecords.map(record => {
                                  const asset = assets.find(a => a.id === record.asset_id)
                                  return (
                                    <TableRow key={record.id}>
                                      <TableCell>{formatDate(record.service_date)}</TableCell>
                                      <TableCell className="font-medium">{asset?.asset_tag || record.asset_id}</TableCell>
                                      <TableCell><Badge variant="outline">{record.service_type}</Badge></TableCell>
                                      <TableCell>{record.description}</TableCell>
                                      <TableCell>{record.vendor_name || '—'}</TableCell>
                                      <TableCell>{formatCurrency(record.total_cost)}</TableCell>
                                      <TableCell>
                                        {record.condition_before && record.condition_after && (
                                          <div className="flex items-center gap-1">
                                            <Badge className={`${getConditionBadge(record.condition_before)} text-white text-xs`}>{record.condition_before}</Badge>
                                            <span>→</span>
                                            <Badge className={`${getConditionBadge(record.condition_after)} text-white text-xs`}>{record.condition_after}</Badge>
                                          </div>
                                        )}
                                      </TableCell>
                                    </TableRow>
                                  )
                                })}
                              </TableBody>
                            </Table>
                          ) : (
                            <div className="text-center py-12 text-gray-500">
                              <FileText className="h-16 w-16 mx-auto mb-4 text-gray-300" />
                              <p className="text-lg font-medium mb-2">No service records</p>
                              <p>Service records are created when work orders are completed</p>
                            </div>
                          )}
                        </CardContent>
                      </Card>
                    </TabsContent>

                    {/* Contracts Tab */}
                    <TabsContent value="contracts">
                      <Card className="bg-white shadow-sm">
                        <CardHeader>
                          <CardTitle>Contracts & Warranties</CardTitle>
                          <CardDescription>Manage service contracts, AMCs, and warranties</CardDescription>
                        </CardHeader>
                        <CardContent>
                          {contracts.length > 0 ? (
                            <Table>
                              <TableHeader>
                                <TableRow>
                                  <TableHead>Contract #</TableHead>
                                  <TableHead>Asset</TableHead>
                                  <TableHead>Type</TableHead>
                                  <TableHead>Provider</TableHead>
                                  <TableHead>Period</TableHead>
                                  <TableHead>Cost</TableHead>
                                  <TableHead>Status</TableHead>
                                </TableRow>
                              </TableHeader>
                              <TableBody>
                                {contracts.map(contract => {
                                  const asset = assets.find(a => a.id === contract.asset_id)
                                  return (
                                    <TableRow key={contract.id}>
                                      <TableCell className="font-medium">{contract.contract_number}</TableCell>
                                      <TableCell>{asset?.asset_tag || contract.asset_id}</TableCell>
                                      <TableCell><Badge variant="outline">{contract.contract_type.replace('_', ' ')}</Badge></TableCell>
                                      <TableCell>{contract.provider_name}</TableCell>
                                      <TableCell>
                                        <div className="text-sm">
                                          <div>{formatDate(contract.start_date)}</div>
                                          <div className="text-gray-500">to {formatDate(contract.end_date)}</div>
                                        </div>
                                      </TableCell>
                                      <TableCell>{formatCurrency(contract.cost)}</TableCell>
                                      <TableCell>
                                        {contract.is_expired ? (<Badge className="bg-red-500 text-white">Expired</Badge>) : 
                                         contract.days_until_expiry !== undefined && contract.days_until_expiry < 30 ? (<Badge className="bg-orange-500 text-white">Expiring Soon</Badge>) : 
                                         (<Badge className="bg-green-500 text-white">Active</Badge>)}
                                      </TableCell>
                                    </TableRow>
                                  )
                                })}
                              </TableBody>
                            </Table>
                          ) : (
                            <div className="text-center py-12 text-gray-500">
                              <Shield className="h-16 w-16 mx-auto mb-4 text-gray-300" />
                              <p className="text-lg font-medium mb-2">No contracts</p>
                              <p>Add service contracts and warranties to track coverage</p>
                            </div>
                          )}
                        </CardContent>
                      </Card>
                    </TabsContent>

                    {/* Alerts Tab */}
                    <TabsContent value="alerts">
                      <Card className="bg-white shadow-sm">
                        <CardHeader>
                          <CardTitle>All Alerts</CardTitle>
                          <CardDescription>System-wide alerts and notifications</CardDescription>
                        </CardHeader>
                        <CardContent>
                          {alerts.length > 0 ? (
                            <div className="space-y-3">
                              {alerts.map((alert, idx) => (
                                <div key={idx} className={`flex items-start gap-4 p-4 rounded-lg border ${
                                  alert.severity === 'critical' ? 'bg-red-50 border-red-200' :
                                  alert.severity === 'high' ? 'bg-orange-50 border-orange-200' :
                                  alert.severity === 'medium' ? 'bg-yellow-50 border-yellow-200' : 'bg-blue-50 border-blue-200'
                                }`}>
                                  {getAlertIcon(alert.severity)}
                                  <div className="flex-1">
                                    <div className="flex items-center gap-2 mb-1">
                                      <span className="font-medium">{alert.asset_tag}</span>
                                      <span className="text-gray-500">—</span>
                                      <span className="text-gray-700">{alert.asset_name}</span>
                                    </div>
                                    <p className="text-sm text-gray-600">{alert.message}</p>
                                  </div>
                                  <div className="flex flex-col items-end gap-2">
                                    <Badge className={alert.severity === 'critical' ? 'bg-red-500' : alert.severity === 'high' ? 'bg-orange-500' : alert.severity === 'medium' ? 'bg-yellow-500' : 'bg-blue-500'}>{alert.severity}</Badge>
                                    <Badge variant="outline">{(alert.alert_type || 'unknown').replace(/_/g, ' ')}</Badge>
                                  </div>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div className="text-center py-12 text-gray-500">
                              <CheckCircle className="h-16 w-16 mx-auto mb-4 text-green-300" />
                              <p className="text-lg font-medium mb-2">No alerts</p>
                              <p>All assets are in good standing</p>
                            </div>
                          )}
                        </CardContent>
                      </Card>
                    </TabsContent>

                    {/* Categories Tab */}
                    <TabsContent value="categories">
            <Card className="bg-white shadow-sm">
              <CardHeader>
                <CardTitle>Asset Categories</CardTitle>
                <CardDescription>Configured asset categories with default depreciation rules</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Code</TableHead>
                      <TableHead>Name</TableHead>
                      <TableHead>Type</TableHead>
                      <TableHead>Useful Life</TableHead>
                      <TableHead>Depreciation Method</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {categories.map(category => (
                      <TableRow key={category.id}>
                        <TableCell className="font-medium">{category.code}</TableCell>
                        <TableCell>{category.name}</TableCell>
                        <TableCell><Badge variant="outline">{category.asset_type}</Badge></TableCell>
                        <TableCell>{category.default_useful_life_months} months</TableCell>
                        <TableCell>
                          <Badge variant="secondary">{category.default_depreciation_method.replace('_', ' ')}</Badge>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Engine Results Tab */}
          <TabsContent value="engine">
            {engineResult ? (
              <div className="space-y-6">
                <Card className="bg-white shadow-sm">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <div>
                        <CardTitle>Engine Run: {engineResult.run_id}</CardTitle>
                        <CardDescription>Lifespan calculations completed for {COMPANY_NAME}</CardDescription>
                      </div>
                      <Badge className="bg-green-500 text-white">
                        <CheckCircle className="h-3 w-3 mr-1" />
                        {engineResult.status}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="text-center p-4 bg-blue-50 rounded-lg">
                        <div className="text-2xl font-bold text-blue-600">{engineResult.summary.total_assets}</div>
                        <div className="text-sm text-gray-500">Total Assets</div>
                      </div>
                      <div className="text-center p-4 bg-green-50 rounded-lg">
                        <div className="text-2xl font-bold text-green-600">{engineResult.summary.processed}</div>
                        <div className="text-sm text-gray-500">Processed</div>
                      </div>
                      <div className="text-center p-4 bg-purple-50 rounded-lg">
                        <div className="text-2xl font-bold text-purple-600">{engineResult.summary.success_rate}</div>
                        <div className="text-sm text-gray-500">Success Rate</div>
                      </div>
                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <div className="text-2xl font-bold">{engineResult.summary.duration_seconds.toFixed(2)}s</div>
                        <div className="text-sm text-gray-500">Duration</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card className="bg-white shadow-sm">
                  <CardHeader><CardTitle>Calculation Summary</CardTitle></CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                      <div className="p-4 border rounded-lg">
                        <div className="text-sm text-gray-500 mb-1">Total Book Value</div>
                        <div className="text-xl font-bold">{formatCurrency(engineResult.summary.total_book_value)}</div>
                      </div>
                      <div className="p-4 border rounded-lg">
                        <div className="text-sm text-gray-500 mb-1">Avg Book Value</div>
                        <div className="text-xl font-bold">{formatCurrency(engineResult.summary.avg_book_value)}</div>
                      </div>
                      <div className="p-4 border rounded-lg">
                        <div className="text-sm text-gray-500 mb-1">Avg Health Score</div>
                        <div className="text-xl font-bold">{engineResult.summary.avg_health_score.toFixed(1)}%</div>
                      </div>
                      <div className="p-4 border rounded-lg">
                        <div className="text-sm text-gray-500 mb-1">Critical Health</div>
                        <div className="text-xl font-bold text-red-600">{engineResult.summary.critical_health_count}</div>
                      </div>
                      <div className="p-4 border rounded-lg">
                        <div className="text-sm text-gray-500 mb-1">Avg RUL (Days)</div>
                        <div className="text-xl font-bold">{engineResult.summary.avg_remaining_life_days.toFixed(0)}</div>
                      </div>
                      <div className="p-4 border rounded-lg">
                        <div className="text-sm text-gray-500 mb-1">EOL within 180 days</div>
                        <div className="text-xl font-bold text-orange-600">{engineResult.summary.eol_within_180_days}</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card className="bg-white shadow-sm">
                  <CardHeader><CardTitle>Asset Results</CardTitle></CardHeader>
                  <CardContent>
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Asset Tag</TableHead>
                          <TableHead>Status</TableHead>
                          <TableHead>Net Book Value</TableHead>
                          <TableHead>RUL (Days)</TableHead>
                          <TableHead>Health Score</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {engineResult.sample_results.map(result => (
                          <TableRow key={result.asset_id}>
                            <TableCell className="font-medium">{result.asset_tag}</TableCell>
                            <TableCell><Badge className="bg-green-500 text-white">{result.status}</Badge></TableCell>
                            <TableCell>{formatCurrency(result.net_book_value)}</TableCell>
                            <TableCell>{result.remaining_life_days}</TableCell>
                            <TableCell>
                              <Badge className={`${getHealthColor(result.health_score)} text-white`}>
                                {result.health_score.toFixed(1)}%
                              </Badge>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </CardContent>
                </Card>
              </div>
            ) : (
              <Card className="bg-white shadow-sm">
                <CardContent className="py-12">
                  <div className="text-center text-gray-500">
                    <Play className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                    <p className="text-lg font-medium mb-2">No engine runs yet</p>
                    <p className="mb-4">Click "Run Engine" to calculate depreciation, RUL, and health scores for all assets.</p>
                    <Button onClick={runEngine} disabled={engineRunning} className="bg-green-600 hover:bg-green-700">
                      <Play className="h-4 w-4 mr-2" />
                      Run Lifespan Engine
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white px-6 py-4 mt-auto">
        <div className="flex items-center justify-between text-sm text-gray-500">
          <div>{COMPANY_NAME} - Asset Management System v1.0.0</div>
          <div className="flex items-center gap-4">
            <a href={`${API_URL}/docs`} target="_blank" rel="noopener noreferrer" className="hover:text-blue-600">API Docs</a>
            <a href={`${API_URL}/redoc`} target="_blank" rel="noopener noreferrer" className="hover:text-blue-600">ReDoc</a>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
