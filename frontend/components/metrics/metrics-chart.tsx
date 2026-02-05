'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

interface MetricsChartProps {
  title: string
  description?: string
  children?: React.ReactNode
}

/**
 * Placeholder chart component.
 * In production, integrate with a charting library like recharts or chart.js
 */
export function MetricsChart({ title, description, children }: MetricsChartProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        {description && <CardDescription>{description}</CardDescription>}
      </CardHeader>
      <CardContent>
        {children || (
          <div className="flex h-64 items-center justify-center rounded-md border border-dashed">
            <div className="text-center">
              <p className="text-sm text-muted-foreground">
                Chart visualization
              </p>
              <p className="text-xs text-muted-foreground mt-1">
                Connect to training metrics API for live data
              </p>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

/**
 * Simple bar representation for metrics
 */
export function MetricBar({
  label,
  value,
  maxValue = 1,
  color = 'primary',
}: {
  label: string
  value: number
  maxValue?: number
  color?: 'primary' | 'success' | 'warning'
}) {
  const percentage = (value / maxValue) * 100

  const colorClasses = {
    primary: 'bg-primary',
    success: 'bg-green-500',
    warning: 'bg-yellow-500',
  }

  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span>{label}</span>
        <span className="font-medium">{(value * 100).toFixed(1)}%</span>
      </div>
      <div className="h-2 rounded-full bg-secondary">
        <div
          className={`h-full rounded-full ${colorClasses[color]}`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  )
}
