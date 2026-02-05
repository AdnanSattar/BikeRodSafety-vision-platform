'use client'

import { RefreshCw, AlertCircle } from 'lucide-react'
import { PageHeader } from '@/components/layout'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Skeleton } from '@/components/ui/skeleton'
import { ModelCard } from '@/components/models'
import { useInferenceConfig, useReloadModel, useSystemStatus } from '@/lib/hooks'

// Static list of available models (in production, this would come from an API)
const availableModels = [
  {
    name: 'YOLOv8n (Best)',
    path: 'runs/detect/train2/weights/best.pt',
    format: 'pt' as const,
    size: '6.2 MB',
  },
  {
    name: 'YOLOv8n (ONNX)',
    path: 'runs/detect/train2/weights/best.onnx',
    format: 'onnx' as const,
    size: '11.7 MB',
  },
  {
    name: 'YOLOv8n (Last)',
    path: 'runs/detect/train2/weights/last.pt',
    format: 'pt' as const,
    size: '6.2 MB',
  },
  {
    name: 'YOLOv8s (Best)',
    path: 'runs/detect/train/weights/best.pt',
    format: 'pt' as const,
    size: '22.5 MB',
  },
]

export default function ModelsPage() {
  const { data: config, isLoading: configLoading } = useInferenceConfig()
  const { data: readiness } = useSystemStatus()
  const reloadMutation = useReloadModel()

  const loadedModelPath = config?.model_path
  const loadedModelName = readiness?.model_name

  const handleLoadModel = async (path: string) => {
    try {
      await reloadMutation.mutateAsync(path)
    } catch (error) {
      // Error handled by mutation
    }
  }

  return (
    <>
      <PageHeader
        title="Models"
        description="Manage and switch between model versions"
      >
        <Button
          variant="outline"
          onClick={() => reloadMutation.mutate(undefined)}
          disabled={reloadMutation.isPending}
        >
          <RefreshCw className={`mr-2 h-4 w-4 ${reloadMutation.isPending ? 'animate-spin' : ''}`} />
          Reload Current
        </Button>
      </PageHeader>

      {/* Error Alert */}
      {reloadMutation.error && (
        <Alert variant="destructive" className="mb-6">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>
            {reloadMutation.error.message}
          </AlertDescription>
        </Alert>
      )}

      {/* Current Model Info */}
      <Card className="mb-6">
        <CardHeader>
          <CardTitle>Currently Loaded</CardTitle>
          <CardDescription>
            Active model for inference
          </CardDescription>
        </CardHeader>
        <CardContent>
          {configLoading ? (
            <div className="space-y-2">
              <Skeleton className="h-4 w-48" />
              <Skeleton className="h-4 w-64" />
            </div>
          ) : config?.model_loaded ? (
            <dl className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <dt className="text-muted-foreground">Model Name</dt>
                <dd className="font-medium">{loadedModelName || 'Unknown'}</dd>
              </div>
              <div>
                <dt className="text-muted-foreground">Format</dt>
                <dd className="font-medium">{config.model_format?.toUpperCase()}</dd>
              </div>
              <div>
                <dt className="text-muted-foreground">Path</dt>
                <dd className="font-mono text-xs">{loadedModelPath}</dd>
              </div>
              <div>
                <dt className="text-muted-foreground">Device</dt>
                <dd className="font-medium">{readiness?.device || 'N/A'}</dd>
              </div>
            </dl>
          ) : (
            <p className="text-muted-foreground">No model loaded</p>
          )}
        </CardContent>
      </Card>

      {/* Available Models */}
      <div className="grid gap-4 md:grid-cols-2">
        {availableModels.map((model) => (
          <ModelCard
            key={model.path}
            name={model.name}
            format={model.format}
            path={model.path}
            size={model.size}
            isLoaded={loadedModelPath?.includes(model.path.split('/').pop() || '')}
            onLoad={() => handleLoadModel(model.path)}
            isLoading={reloadMutation.isPending}
          />
        ))}
      </div>

      {/* Model Comparison Note */}
      <Card className="mt-6">
        <CardHeader>
          <CardTitle>Model Comparison</CardTitle>
          <CardDescription>
            Performance characteristics of available models
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="py-2 text-left font-medium">Model</th>
                  <th className="py-2 text-left font-medium">Params</th>
                  <th className="py-2 text-left font-medium">Precision</th>
                  <th className="py-2 text-left font-medium">Recall</th>
                  <th className="py-2 text-left font-medium">mAP@50</th>
                  <th className="py-2 text-left font-medium">Inference</th>
                </tr>
              </thead>
              <tbody>
                <tr className="border-b">
                  <td className="py-2">YOLOv8n</td>
                  <td className="py-2 text-muted-foreground">3.0M</td>
                  <td className="py-2">75.4%</td>
                  <td className="py-2">71.4%</td>
                  <td className="py-2">72.0%</td>
                  <td className="py-2 text-muted-foreground">~18ms</td>
                </tr>
                <tr>
                  <td className="py-2">YOLOv8s</td>
                  <td className="py-2 text-muted-foreground">11.1M</td>
                  <td className="py-2">90.5%</td>
                  <td className="py-2">68.5%</td>
                  <td className="py-2">75.3%</td>
                  <td className="py-2 text-muted-foreground">~76ms</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p className="mt-4 text-xs text-muted-foreground">
            YOLOv8n offers faster inference and better recall, making it ideal for real-time detection.
            YOLOv8s provides higher precision but with slower inference times.
          </p>
        </CardContent>
      </Card>
    </>
  )
}
