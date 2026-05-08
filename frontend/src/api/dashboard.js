import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const dashboardAPI = {
  async getECSList(pageNumber = 1, pageSize = 100) {
    const response = await api.get('/ecs/list', {
      params: { page_number: pageNumber, page_size: pageSize }
    })
    return response.data
  },

  async getRDSList(pageNumber = 1, pageSize = 100) {
    const response = await api.get('/rds/list', {
      params: { page_number: pageNumber, page_size: pageSize }
    })
    return response.data
  },

  async getOSSBuckets() {
    const response = await api.get('/oss/buckets')
    return response.data
  },

  async getAlertHistory(status = 'firing', pageNumber = 1, pageSize = 100) {
    const response = await api.get('/monitor/alerts/history', {
      params: { status, page_number: pageNumber, page_size: pageSize }
    })
    return response.data
  },

  async getMetricData(params) {
    const response = await api.post('/monitor/metrics/data', params)
    return response.data
  },

  async getDashboardData() {
    const [ecsData, rdsData, ossData, alertData] = await Promise.all([
      this.getECSList(),
      this.getRDSList(),
      this.getOSSBuckets(),
      this.getAlertHistory()
    ])

    return {
      ecs: ecsData,
      rds: rdsData,
      oss: ossData,
      alerts: alertData
    }
  },

  async getECSMetrics(instanceIds, metricName, startTime, endTime, period = 3600) {
    const promises = instanceIds.map(instanceId => 
      this.getMetricData({
        namespace: 'acs_ecs_dashboard',
        metric_name: metricName,
        dimensions: [{ key: 'instanceId', value: instanceId }],
        start_time: String(startTime),
        end_time: String(endTime),
        period,
        statistics: ['Average']
      })
    )
    
    const results = await Promise.all(promises)
    return results
  }
}

export default dashboardAPI
