'use client'

import { CheckCircle2, HardDrive, Cpu, Zap } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

interface ModelCardProps {
  name: string
  format: 'pt' | 'onnx'
  path: string
  size?: string
  isLoaded?: boolean
  onLoad?: () => void
  isLoading?: boolean
}

export function ModelCard({
  name,
  format,
  path,
  size,
  isLoaded,
  onLoad,
  isLoading,
}: ModelCardProps) {
  return (
    <Card className={isLoaded ? 'border-primary' : undefined}>
      <CardHeader className="flex flex-row items-start justify-between space-y-0">
        <div className="flex items-center gap-2">
          <HardDrive className="h-5 w-5 text-muted-foreground" />
          <CardTitle className="text-base">{name}</CardTitle>
        </div>
        <div className="flex items-center gap-2">
          {isLoaded && (
            <Badge variant="success">
              <CheckCircle2 className="mr-1 h-3 w-3" />
              Loaded
            </Badge>
          )}
          <Badge variant={format === 'onnx' ? 'secondary' : 'outline'}>
            {format.toUpperCase()}
          </Badge>
        </div>
      </CardHeader>
      <CardContent>
        <dl className="space-y-2 text-sm">
          <div className="flex items-center gap-2">
            <dt className="text-muted-foreground">Path:</dt>
            <dd className="font-mono text-xs truncate">{path}</dd>
          </div>
          {size && (
            <div className="flex items-center gap-2">
              <dt className="text-muted-foreground">Size:</dt>
              <dd>{size}</dd>
            </div>
          )}
        </dl>

        {!isLoaded && onLoad && (
          <Button
            className="mt-4 w-full"
            variant="outline"
            onClick={onLoad}
            disabled={isLoading}
          >
            <Zap className="mr-2 h-4 w-4" />
            Load Model
          </Button>
        )}
      </CardContent>
    </Card>
  )
}
