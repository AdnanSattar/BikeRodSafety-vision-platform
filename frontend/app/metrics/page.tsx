'use client'

import { Target, Crosshair, BarChart3, Clock, TrendingUp, Gauge } from 'lucide-react'
import { PageHeader } from '@/components/layout'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { MetricCard, MetricsChart, MetricBar } from '@/components/metrics'

// Static metrics from training (would come from API in production)
const trainingMetrics = {
  yolov8n: {
    precision: 0.754,
    recall: 0.714,
    map50: 0.720,
    map50_95: 0.426,
    inferenceTime: 18,
    params: '3.0M',
    gflops: 8.1,
  },
  yolov8s: {
    precision: 0.905,
    recall: 0.685,
    map50: 0.753,
    map50_95: 0.451,
    inferenceTime: 76,
    params: '11.1M',
    gflops: 28.4,
  },
}

export default function MetricsPage() {
  return (
    <>
      <PageHeader
        title="Metrics"
        description="Model performance and training metrics"
      />

      {/* Summary Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-6">
        <MetricCard
          title="Best mAP@50"
          value="75.3%"
          subtitle="YOLOv8s"
          trend="up"
          trendValue="+3.3%"
          icon={Target}
        />
        <MetricCard
          title="Best Recall"
          value="71.4%"
          subtitle="YOLOv8n"
          trend="up"
          trendValue="+4.2%"
          icon={Crosshair}
        />
        <MetricCard
          title="Fastest Inference"
          value="18ms"
          subtitle="YOLOv8n"
          icon={Clock}
        />
        <MetricCard
          title="Highest Precision"
          value="90.5%"
          subtitle="YOLOv8s"
          trend="up"
          icon={Gauge}
        />
      </div>

      {/* Model Comparison Tabs */}
      <Tabs defaultValue="comparison" className="space-y-6">
        <TabsList>
          <TabsTrigger value="comparison">Model Comparison</TabsTrigger>
          <TabsTrigger value="yolov8n">YOLOv8n Details</TabsTrigger>
          <TabsTrigger value="yolov8s">YOLOv8s Details</TabsTrigger>
        </TabsList>

        <TabsContent value="comparison" className="space-y-6">
          <div className="grid gap-6 lg:grid-cols-2">
            {/* Precision/Recall Comparison */}
            <Card>
              <CardHeader>
                <CardTitle>Detection Performance</CardTitle>
                <CardDescription>
                  Precision and recall comparison between models
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div>
                  <h4 className="text-sm font-medium mb-3">YOLOv8n</h4>
                  <div className="space-y-3">
                    <MetricBar
                      label="Precision"
                      value={trainingMetrics.yolov8n.precision}
                      color="primary"
                    />
                    <MetricBar
                      label="Recall"
                      value={trainingMetrics.yolov8n.recall}
                      color="success"
                    />
                  </div>
                </div>
                <div>
                  <h4 className="text-sm font-medium mb-3">YOLOv8s</h4>
                  <div className="space-y-3">
                    <MetricBar
                      label="Precision"
                      value={trainingMetrics.yolov8s.precision}
                      color="primary"
                    />
                    <MetricBar
                      label="Recall"
                      value={trainingMetrics.yolov8s.recall}
                      color="success"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* mAP Comparison */}
            <Card>
              <CardHeader>
                <CardTitle>Mean Average Precision</CardTitle>
                <CardDescription>
                  mAP at different IoU thresholds
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div>
                  <h4 className="text-sm font-medium mb-3">YOLOv8n</h4>
                  <div className="space-y-3">
                    <MetricBar
                      label="mAP@50"
                      value={trainingMetrics.yolov8n.map50}
                      color="primary"
                    />
                    <MetricBar
                      label="mAP@50-95"
                      value={trainingMetrics.yolov8n.map50_95}
                      color="warning"
                    />
                  </div>
                </div>
                <div>
                  <h4 className="text-sm font-medium mb-3">YOLOv8s</h4>
                  <div className="space-y-3">
                    <MetricBar
                      label="mAP@50"
                      value={trainingMetrics.yolov8s.map50}
                      color="primary"
                    />
                    <MetricBar
                      label="mAP@50-95"
                      value={trainingMetrics.yolov8s.map50_95}
                      color="warning"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Inference Speed Comparison */}
          <Card>
            <CardHeader>
              <CardTitle>Inference Performance</CardTitle>
              <CardDescription>
                Speed and computational requirements
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b">
                      <th className="py-3 text-left font-medium">Model</th>
                      <th className="py-3 text-left font-medium">Parameters</th>
                      <th className="py-3 text-left font-medium">GFLOPs</th>
                      <th className="py-3 text-left font-medium">Inference Time</th>
                      <th className="py-3 text-left font-medium">FPS (approx)</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="border-b">
                      <td className="py-3 font-medium">YOLOv8n</td>
                      <td className="py-3 text-muted-foreground">{trainingMetrics.yolov8n.params}</td>
                      <td className="py-3 text-muted-foreground">{trainingMetrics.yolov8n.gflops}</td>
                      <td className="py-3">{trainingMetrics.yolov8n.inferenceTime}ms</td>
                      <td className="py-3 text-green-600">~55 FPS</td>
                    </tr>
                    <tr>
                      <td className="py-3 font-medium">YOLOv8s</td>
                      <td className="py-3 text-muted-foreground">{trainingMetrics.yolov8s.params}</td>
                      <td className="py-3 text-muted-foreground">{trainingMetrics.yolov8s.gflops}</td>
                      <td className="py-3">{trainingMetrics.yolov8s.inferenceTime}ms</td>
                      <td className="py-3 text-yellow-600">~13 FPS</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="yolov8n" className="space-y-6">
          <div className="grid gap-4 md:grid-cols-3">
            <MetricCard
              title="Precision"
              value="75.4%"
              icon={Target}
            />
            <MetricCard
              title="Recall"
              value="71.4%"
              icon={Crosshair}
            />
            <MetricCard
              title="mAP@50"
              value="72.0%"
              icon={BarChart3}
            />
          </div>

          <MetricsChart
            title="Training Loss Curves"
            description="Box, classification, and DFL loss over epochs"
          />

          <MetricsChart
            title="Precision-Recall Curve"
            description="Detection performance at various thresholds"
          />
        </TabsContent>

        <TabsContent value="yolov8s" className="space-y-6">
          <div className="grid gap-4 md:grid-cols-3">
            <MetricCard
              title="Precision"
              value="90.5%"
              icon={Target}
            />
            <MetricCard
              title="Recall"
              value="68.5%"
              icon={Crosshair}
            />
            <MetricCard
              title="mAP@50"
              value="75.3%"
              icon={BarChart3}
            />
          </div>

          <MetricsChart
            title="Training Loss Curves"
            description="Box, classification, and DFL loss over epochs"
          />

          <MetricsChart
            title="Precision-Recall Curve"
            description="Detection performance at various thresholds"
          />
        </TabsContent>
      </Tabs>

      {/* Training Notes */}
      <Card className="mt-6">
        <CardHeader>
          <CardTitle>Training Notes</CardTitle>
          <CardDescription>
            Key observations from the training experiments
          </CardDescription>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2 text-sm text-muted-foreground">
            <li>
              <strong className="text-foreground">Dataset:</strong> 44 training images, 11 validation images
            </li>
            <li>
              <strong className="text-foreground">Object type:</strong> Thin vertical safety rods (challenging detection target)
            </li>
            <li>
              <strong className="text-foreground">YOLOv8n advantage:</strong> Better recall and faster inference, ideal for real-time detection
            </li>
            <li>
              <strong className="text-foreground">YOLOv8s advantage:</strong> Higher precision and mAP, better for accuracy-critical applications
            </li>
            <li>
              <strong className="text-foreground">FP32 mode:</strong> Enabled for numerical stability on thin object detection
            </li>
          </ul>
        </CardContent>
      </Card>
    </>
  )
}
