'use client'

import { AlertCircle, CheckCircle2, Clock, Cpu, HardDrive, Zap } from 'lucide-react'
import { PageHeader } from '@/components/layout'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { useSystemStatus, useSystemInfo } from '@/lib/hooks'

function StatusCard({
  title,
  value,
  description,
  icon: Icon,
  status,
}: {
  title: string
  value: string | React.ReactNode
  description?: string
  icon: React.ElementType
  status?: 'success' | 'warning' | 'error'
}) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="flex items-center gap-2">
          <div className="text-2xl font-bold">{value}</div>
          {status && (
            <Badge variant={status === 'success' ? 'success' : status === 'warning' ? 'warning' : 'destructive'}>
              {status}
            </Badge>
          )}
        </div>
        {description && (
          <p className="text-xs text-muted-foreground mt-1">{description}</p>
        )}
      </CardContent>
    </Card>
  )
}

function StatusCardSkeleton() {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <Skeleton className="h-4 w-24" />
        <Skeleton className="h-4 w-4" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-8 w-32 mb-1" />
        <Skeleton className="h-3 w-48" />
      </CardContent>
    </Card>
  )
}

export default function DashboardPage() {
  const { data: readiness, isLoading: readinessLoading, error: readinessError } = useSystemStatus()
  const { data: systemInfo, isLoading: infoLoading } = useSystemInfo()

  const isLoading = readinessLoading || infoLoading

  if (readinessError) {
    return (
      <>
        <PageHeader
          title="Dashboard"
          description="System overview and status"
        />
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Connection Error</AlertTitle>
          <AlertDescription>
            Unable to connect to the backend API. Make sure the server is running at{' '}
            <code className="font-mono text-sm">
              {process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}
            </code>
          </AlertDescription>
        </Alert>
      </>
    )
  }

  return (
    <>
      <PageHeader
        title="Dashboard"
        description="System overview and status"
      />

      {/* Status Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {isLoading ? (
          <>
            <StatusCardSkeleton />
            <StatusCardSkeleton />
            <StatusCardSkeleton />
            <StatusCardSkeleton />
          </>
        ) : (
          <>
            <StatusCard
              title="System Status"
              value={readiness?.ready ? 'Ready' : 'Not Ready'}
              description="Model loaded and ready for inference"
              icon={readiness?.ready ? CheckCircle2 : AlertCircle}
              status={readiness?.ready ? 'success' : 'warning'}
            />
            <StatusCard
              title="Model"
              value={readiness?.model_name || 'None'}
              description={`Format: ${readiness?.model_format || 'N/A'}`}
              icon={HardDrive}
            />
            <StatusCard
              title="Device"
              value={readiness?.device || 'N/A'}
              description={systemInfo?.force_fp32 ? 'FP32 mode enabled' : 'Default precision'}
              icon={Cpu}
            />
            <StatusCard
              title="Confidence"
              value={`${((systemInfo?.confidence_threshold || 0.25) * 100).toFixed(0)}%`}
              description={`IOU: ${((systemInfo?.iou_threshold || 0.45) * 100).toFixed(0)}%`}
              icon={Zap}
            />
          </>
        )}
      </div>

      {/* Configuration Details */}
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Inference Configuration</CardTitle>
            <CardDescription>Current model and detection settings</CardDescription>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </div>
            ) : (
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <dt className="text-muted-foreground">Model Path</dt>
                  <dd className="font-mono text-xs truncate max-w-[200px]">
                    {systemInfo?.model_path || 'N/A'}
                  </dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-muted-foreground">Image Size</dt>
                  <dd>{systemInfo?.image_size || 640}px</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-muted-foreground">Device Preference</dt>
                  <dd>{systemInfo?.device_preference || 'auto'}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-muted-foreground">FP32 Mode</dt>
                  <dd>{systemInfo?.force_fp32 ? 'Enabled' : 'Disabled'}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-muted-foreground">Debug Mode</dt>
                  <dd>{systemInfo?.debug_mode ? 'Enabled' : 'Disabled'}</dd>
                </div>
              </dl>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>Common operations</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <a
                href="/inference"
                className="flex items-center gap-2 rounded-md border p-3 hover:bg-secondary/50 transition-colors"
              >
                <Zap className="h-4 w-4" />
                <div>
                  <div className="font-medium text-sm">Run Inference</div>
                  <div className="text-xs text-muted-foreground">
                    Upload an image or video for detection
                  </div>
                </div>
              </a>
              <a
                href="/training"
                className="flex items-center gap-2 rounded-md border p-3 hover:bg-secondary/50 transition-colors"
              >
                <Clock className="h-4 w-4" />
                <div>
                  <div className="font-medium text-sm">View Training</div>
                  <div className="text-xs text-muted-foreground">
                    Check training job status
                  </div>
                </div>
              </a>
              <a
                href="/metrics"
                className="flex items-center gap-2 rounded-md border p-3 hover:bg-secondary/50 transition-colors"
              >
                <CheckCircle2 className="h-4 w-4" />
                <div>
                  <div className="font-medium text-sm">View Metrics</div>
                  <div className="text-xs text-muted-foreground">
                    Model performance charts
                  </div>
                </div>
              </a>
            </div>
          </CardContent>
        </Card>
      </div>
    </>
  )
}
