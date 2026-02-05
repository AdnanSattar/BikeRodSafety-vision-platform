'use client'

import { Activity, Circle } from 'lucide-react'
import { useSystemStatus } from '@/lib/hooks/use-system'
import { cn } from '@/lib/utils/cn'

export function Header() {
  const { data: readiness } = useSystemStatus()

  const isReady = readiness?.ready ?? false
  const modelName = readiness?.model_name ?? 'No model'
  const device = readiness?.device ?? 'unknown'

  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="flex h-14 items-center px-6">
        <div className="flex items-center gap-2 font-semibold">
          <Activity className="h-5 w-5" />
          <span>RodSafe</span>
        </div>

        <div className="ml-auto flex items-center gap-4">
          {/* System Status */}
          <div className="flex items-center gap-2 text-sm">
            <Circle
              className={cn(
                'h-2 w-2 fill-current',
                isReady ? 'text-green-500' : 'text-yellow-500'
              )}
            />
            <span className="text-muted-foreground">
              {isReady ? 'Ready' : 'Loading'}
            </span>
          </div>

          {/* Model Info */}
          <div className="hidden items-center gap-2 text-sm md:flex">
            <span className="text-muted-foreground">Model:</span>
            <span className="font-medium">{modelName}</span>
          </div>

          {/* Device Info */}
          <div className="hidden items-center gap-2 text-sm md:flex">
            <span className="text-muted-foreground">Device:</span>
            <span className="font-mono text-xs">{device}</span>
          </div>
        </div>
      </div>
    </header>
  )
}
