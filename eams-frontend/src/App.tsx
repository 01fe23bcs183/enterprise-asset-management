import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Progress } from '@/components/ui/progress'
import { 
  Play, 
  RefreshCw, 
  Package, 
  Calculator, 
  Activity, 
  AlertTriangle,
  CheckCircle,
  Clock,
  TrendingDown,
  Building2,
  Laptop,
  Car,
  Wrench
} from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface Asset {
  id: string
  asset_tag: string
  name: string
  description: string
  category_id: string
  status: string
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

function App() {
  const [assets, setAssets] = useState<Asset[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [engineResult, setEngineResult] = useState<EngineResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [engineRunning, setEngineRunning] = useState(false)
  const [activeTab, setActiveTab] = useState('dashboard')

  useEffect(() => {
    fetchAssets()
    fetchCategories()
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

  const totalBookValue = assets.reduce((sum, a) => sum + (a.current_book_value || 0), 0)
  const avgHealthScore = assets.filter(a => a.health_score !== null).reduce((sum, a, _, arr) => sum + (a.health_score || 0) / arr.length, 0)
  const criticalAssets = assets.filter(a => a.health_score !== null && a.health_score < 30).length
  const eolSoonAssets = assets.filter(a => a.remaining_life_days !== null && a.remaining_life_days < 180).length

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Building2 className="h-8 w-8 text-blue-600" />
            <div>
              <h1 className="text-xl font-bold text-gray-900">Enterprise Asset Management System</h1>
              <p className="text-sm text-gray-500">Lifespan Engine - Proof of Concept</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="outline" onClick={fetchAssets} disabled={loading}>
              <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
            <Button onClick={runEngine} disabled={engineRunning} className="bg-blue-600 hover:bg-blue-700">
              <Play className={`h-4 w-4 mr-2 ${engineRunning ? 'animate-pulse' : ''}`} />
              {engineRunning ? 'Running Engine...' : 'Run Lifespan Engine'}
            </Button>
          </div>
        </div>
      </header>

      <main className="p-6">
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="mb-6">
            <TabsTrigger value="dashboard">Dashboard</TabsTrigger>
            <TabsTrigger value="assets">Assets</TabsTrigger>
            <TabsTrigger value="categories">Categories</TabsTrigger>
            <TabsTrigger value="engine">Engine Results</TabsTrigger>
          </TabsList>

          <TabsContent value="dashboard">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Total Assets</CardTitle>
                  <Package className="h-4 w-4 text-blue-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{assets.length}</div>
                  <p className="text-xs text-gray-500">{categories.length} categories</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Total Book Value</CardTitle>
                  <Calculator className="h-4 w-4 text-green-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{formatCurrency(totalBookValue)}</div>
                  <p className="text-xs text-gray-500">After depreciation</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Avg Health Score</CardTitle>
                  <Activity className="h-4 w-4 text-yellow-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{avgHealthScore > 0 ? avgHealthScore.toFixed(1) : '—'}</div>
                  <Progress value={avgHealthScore} className="mt-2" />
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between pb-2">
                  <CardTitle className="text-sm font-medium text-gray-500">Alerts</CardTitle>
                  <AlertTriangle className="h-4 w-4 text-red-600" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-red-600">{criticalAssets + eolSoonAssets}</div>
                  <p className="text-xs text-gray-500">{criticalAssets} critical, {eolSoonAssets} EOL soon</p>
                </CardContent>
              </Card>
            </div>

            <Card className="mb-6">
              <CardHeader>
                <CardTitle>Asset Health Overview</CardTitle>
                <CardDescription>Health status of all assets after engine calculation</CardDescription>
              </CardHeader>
              <CardContent>
                {assets.some(a => a.health_score !== null) ? (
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
                            <span className="text-sm font-medium w-12">{asset.health_score !== null && asset.health_score !== undefined ? `${Number(asset.health_score).toFixed(0)}%` : '—'}</span>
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
                    <Calculator className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                    <p>No calculations yet. Click "Run Lifespan Engine" to calculate asset health.</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="assets">
            <Card>
              <CardHeader>
                <CardTitle>Asset Inventory</CardTitle>
                <CardDescription>All tracked assets with current values</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Asset Tag</TableHead>
                      <TableHead>Name</TableHead>
                      <TableHead>Location</TableHead>
                      <TableHead>Purchase Cost</TableHead>
                      <TableHead>Book Value</TableHead>
                      <TableHead>Health</TableHead>
                      <TableHead>RUL (Days)</TableHead>
                      <TableHead>Status</TableHead>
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
                        <TableCell>{asset.location}</TableCell>
                        <TableCell>{formatCurrency(asset.purchase_cost)}</TableCell>
                        <TableCell>
                          {asset.current_book_value !== null ? (
                            <div className="flex items-center gap-1">
                              <TrendingDown className="h-3 w-3 text-gray-400" />
                              {formatCurrency(asset.current_book_value)}
                            </div>
                          ) : '—'}
                        </TableCell>
                        <TableCell>
                                                    {asset.health_score !== null && asset.health_score !== undefined ? (
                                                      <Badge className={`${getHealthColor(asset.health_score)} text-white`}>
                                                        {Number(asset.health_score).toFixed(0)}%
                                                      </Badge>
                                                    ) : '—'}
                        </TableCell>
                        <TableCell>
                          {asset.remaining_life_days !== null ? (
                            <div className="flex items-center gap-1">
                              <Clock className="h-3 w-3 text-gray-400" />
                              {asset.remaining_life_days}
                            </div>
                          ) : '—'}
                        </TableCell>
                        <TableCell>
                          <Badge variant={asset.status === 'active' ? 'default' : 'secondary'}>
                            {asset.status}
                          </Badge>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="categories">
            <Card>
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

          <TabsContent value="engine">
            {engineResult ? (
              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <div>
                        <CardTitle>Engine Run: {engineResult.run_id}</CardTitle>
                        <CardDescription>Lifespan calculations completed</CardDescription>
                      </div>
                      <Badge className="bg-green-500 text-white">
                        <CheckCircle className="h-3 w-3 mr-1" />
                        {engineResult.status}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <div className="text-2xl font-bold text-blue-600">{engineResult.summary.total_assets}</div>
                        <div className="text-sm text-gray-500">Total Assets</div>
                      </div>
                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <div className="text-2xl font-bold text-green-600">{engineResult.summary.processed}</div>
                        <div className="text-sm text-gray-500">Processed</div>
                      </div>
                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <div className="text-2xl font-bold">{engineResult.summary.success_rate}</div>
                        <div className="text-sm text-gray-500">Success Rate</div>
                      </div>
                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <div className="text-2xl font-bold">{engineResult.summary.duration_seconds.toFixed(2)}s</div>
                        <div className="text-sm text-gray-500">Duration</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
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

                <Card>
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
              <Card>
                <CardContent className="py-12">
                  <div className="text-center text-gray-500">
                    <Play className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                    <p className="text-lg font-medium mb-2">No engine runs yet</p>
                    <p className="mb-4">Click "Run Lifespan Engine" to calculate depreciation, RUL, and health scores.</p>
                    <Button onClick={runEngine} disabled={engineRunning}>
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

      <footer className="border-t border-gray-200 bg-white px-6 py-4 mt-auto">
        <div className="flex items-center justify-between text-sm text-gray-500">
          <div>Enterprise Asset Management System v1.0.0</div>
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
