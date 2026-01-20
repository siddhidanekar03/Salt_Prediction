import React, { useState, useEffect } from 'react';
import { Cloud, Wind, Droplets, Thermometer, MapPin, TrendingUp, AlertCircle, CheckCircle2, Calendar } from 'lucide-react';

export default function SaltProductionDashboard() {
  const [selectedRegion, setSelectedRegion] = useState('kutch');
  const [loading, setLoading] = useState(false);
  const [forecast, setForecast] = useState(null);
  const [weeklyPrediction, setWeeklyPrediction] = useState(null);

  // Region coordinates
  const regions = {
    kutch: { name: '🏜️ Kutch', lat: 23.915, lon: 70.367, color: 'from-cyan-500 to-blue-600' },
    bhavnagar: { name: '🌊 Bhavnagar', lat: 21.766, lon: 71.915, color: 'from-blue-500 to-indigo-600' },
    jamnagar: { name: '⚙️ Jamnagar', lat: 22.469, lon: 70.048, color: 'from-indigo-500 to-purple-600' },
    maliya: { name: '🏭 Maliya', lat: 21.871, lon: 70.142, color: 'from-purple-500 to-pink-600' },
    littlerann: { name: '🌅 Little Rann', lat: 23.2, lon: 71.5, color: 'from-pink-500 to-rose-600' },
    surat: { name: '🏙️ Surat', lat: 21.170, lon: 72.831, color: 'from-rose-500 to-orange-600' },
    dahej: { name: '🏗️ Dahej', lat: 21.654, lon: 72.389, color: 'from-orange-500 to-amber-600' }
  };

  // Mock API data generator
  const generateMockForecast = (regionKey) => {
    const baseTemp = { kutch: 25, bhavnagar: 24, jamnagar: 25.5, maliya: 24.5, littlerann: 23.5, surat: 24, dahej: 24.5 }[regionKey] || 24;
    
    return {
      list: Array(5).fill(0).map((_, i) => ({
        dt_txt: new Date(Date.now() + i * 86400000).toISOString().split('T')[0] + ' 12:00:00',
        main: {
          temp: baseTemp + Math.sin(i) * 3 + Math.random() * 2,
          temp_max: baseTemp + 3 + Math.sin(i) * 3 + Math.random() * 2,
          temp_min: baseTemp - 3 + Math.sin(i) * 3 + Math.random() * 2,
          humidity: 60 + Math.sin(i) * 10 + Math.random() * 5
        },
        wind: {
          speed: 5 + Math.sin(i) * 2 + Math.random() * 1.5,
          deg: 320 + (i % 3) * 20 + Math.random() * 10,
          gust: 8 + Math.sin(i) * 2.5 + Math.random() * 1.5
        },
        pop: Math.max(0, 0.1 + Math.sin(i) * 0.2 + Math.random() * 0.15)
      }))
    };
  };

  // Aggregate to weekly
  const aggregateToWeekly = (dailyForecast) => {
    const days = dailyForecast.list;
    const windSpeeds = days.map(d => d.wind.gust * 3.6);
    const humidities = days.map(d => d.main.humidity);
    const precips = days.map(d => d.pop * 10);
    const tempMaxes = days.map(d => d.main.temp_max);
    const tempMeans = days.map(d => d.main.temp);
    const tempMins = days.map(d => d.main.temp_min);
    const windDirs = days.map(d => d.wind.deg);

    return {
      windSpeedMax: Math.max(...windSpeeds),
      humidityMean: (humidities.reduce((a, b) => a + b) / humidities.length).toFixed(2),
      precipitationSum: precips.reduce((a, b) => a + b).toFixed(2),
      tempMax: Math.max(...tempMaxes).toFixed(2),
      tempMean: (tempMeans.reduce((a, b) => a + b) / tempMeans.length).toFixed(2),
      tempMin: Math.min(...tempMins).toFixed(2),
      windDir: (windDirs.reduce((a, b) => a + b) / windDirs.length).toFixed(0),
      periodStart: days[0].dt_txt,
      periodEnd: days[days.length - 1].dt_txt
    };
  };

  // Simple ML prediction (mock - in real scenario, call backend)
  const makePrediction = (features) => {
    // Simple heuristic for demo
    const score = 
      (features.windSpeedMax / 50) * 0.2 +
      (features.humidityMean / 100) * 0.2 +
      (1 - features.precipitationSum / 50) * 0.2 +
      ((features.tempMean - 15) / 35) * 0.2 +
      ((360 - Math.abs(features.windDir - 315)) / 360) * 0.2;

    const prob1 = (score * 0.5 + 0.5).toFixed(4);
    const prob0 = (1 - prob1).toFixed(4);
    const prediction = prob1 > 0.5 ? 1 : 0;
    const confidence = (Math.max(prob1, prob0) * 100).toFixed(2);

    return { prediction, confidence, prob0, prob1 };
  };

  const handleRegionChange = async (regionKey) => {
    setSelectedRegion(regionKey);
    setLoading(true);
    
    // Simulate API call
    setTimeout(() => {
      const mockForecast = generateMockForecast(regionKey);
      const weekly = aggregateToWeekly(mockForecast);
      const pred = makePrediction(weekly);
      
      setForecast(mockForecast);
      setWeeklyPrediction({ ...weekly, ...pred });
      setLoading(false);
    }, 500);
  };

  // Load initial data
  useEffect(() => {
    handleRegionChange('kutch');
  }, []);

  const currentRegion = regions[selectedRegion];
  const isPositive = weeklyPrediction?.prediction === 1;

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800 p-4 md:p-8">
      {/* Animated Background Elements */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-20 right-10 w-72 h-72 bg-cyan-500/10 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute bottom-20 left-10 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl animate-pulse" style={{animationDelay: '1s'}}></div>
      </div>

      <div className="relative z-10 max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-12">
          <div className="flex items-center gap-4 mb-4">
            <div className="text-6xl">🧂</div>
            <div>
              <h1 className="text-5xl font-black text-white tracking-tight">SALT PRODUCTION</h1>
              <p className="text-cyan-400 text-lg font-semibold">Weekly Weather Intelligence</p>
            </div>
          </div>
          <p className="text-slate-400 text-sm max-w-2xl">AI-powered predictions for optimal salt farming conditions across Gujarat regions</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          {/* Region Selector - Sidebar */}
          <div className="lg:col-span-1">
            <div className="sticky top-8 bg-gradient-to-b from-slate-800/80 to-slate-900/80 backdrop-blur-xl rounded-2xl p-6 border border-slate-700/50 shadow-2xl">
              <h2 className="text-xs font-black text-slate-300 uppercase tracking-widest mb-4">📍 Select Region</h2>
              <div className="space-y-2">
                {Object.entries(regions).map(([key, region]) => (
                  <button
                    key={key}
                    onClick={() => handleRegionChange(key)}
                    className={`w-full text-left p-3 rounded-lg transition-all duration-300 font-semibold text-sm ${
                      selectedRegion === key
                        ? `bg-gradient-to-r ${region.color} text-white shadow-lg scale-105`
                        : 'bg-slate-700/50 text-slate-300 hover:bg-slate-600/50'
                    }`}
                  >
                    {region.name}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-4 space-y-6">
            {loading ? (
              <div className="flex items-center justify-center h-96">
                <div className="animate-spin">
                  <Cloud className="w-16 h-16 text-cyan-400" />
                </div>
              </div>
            ) : weeklyPrediction ? (
              <>
                {/* Big Prediction Card */}
                <div className={`bg-gradient-to-br ${currentRegion.color} rounded-3xl p-8 md:p-12 text-white shadow-2xl border border-white/20 overflow-hidden relative`}>
                  <div className="absolute top-0 right-0 w-96 h-96 bg-white/10 rounded-full -mr-48 -mt-48"></div>
                  
                  <div className="relative z-10">
                    <div className="flex items-start justify-between mb-8">
                      <div>
                        <h2 className="text-4xl md:text-5xl font-black mb-2">{currentRegion.name}</h2>
                        <p className="text-white/80">Weekly Forecast Analysis</p>
                      </div>
                      <div className="text-6xl">
                        {isPositive ? '✅' : '⚠️'}
                      </div>
                    </div>

                    {/* Main Prediction */}
                    <div className="bg-white/20 backdrop-blur-sm rounded-2xl p-8 mb-8 border border-white/30">
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div>
                          <p className="text-white/70 text-sm uppercase tracking-wider mb-2">Prediction</p>
                          <p className="text-5xl font-black text-white">CLASS {weeklyPrediction.prediction}</p>
                          <p className="text-white/80 text-sm mt-1">
                            {isPositive ? '✨ Favorable Conditions' : '⚡ Unfavorable Conditions'}
                          </p>
                        </div>
                        <div>
                          <p className="text-white/70 text-sm uppercase tracking-wider mb-2">Confidence</p>
                          <p className="text-5xl font-black text-white">{weeklyPrediction.confidence}%</p>
                          <div className="w-full bg-white/20 rounded-full h-2 mt-3">
                            <div 
                              className="bg-white h-2 rounded-full transition-all duration-500"
                              style={{ width: `${weeklyPrediction.confidence}%` }}
                            ></div>
                          </div>
                        </div>
                        <div>
                          <p className="text-white/70 text-sm uppercase tracking-wider mb-2">Class Probabilities</p>
                          <div className="space-y-2">
                            <p className="text-white">P(Class 0): <span className="font-black">{(weeklyPrediction.prob0 * 100).toFixed(1)}%</span></p>
                            <p className="text-white">P(Class 1): <span className="font-black">{(weeklyPrediction.prob1 * 100).toFixed(1)}%</span></p>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* Period Info */}
                    <div className="flex items-center gap-2 text-white/70 text-sm">
                      <Calendar className="w-4 h-4" />
                      <span>{weeklyPrediction.periodStart.split(' ')[0]} to {weeklyPrediction.periodEnd.split(' ')[0]}</span>
                    </div>
                  </div>
                </div>

                {/* Weather Metrics Grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <MetricCard 
                    icon={<Wind className="w-6 h-6" />} 
                    title="Wind Speed Max" 
                    value={weeklyPrediction.windSpeedMax.toFixed(1)} 
                    unit="km/h"
                    color="from-blue-500 to-cyan-500"
                  />
                  <MetricCard 
                    icon={<Droplets className="w-6 h-6" />} 
                    title="Humidity (Avg)" 
                    value={weeklyPrediction.humidityMean} 
                    unit="%"
                    color="from-blue-500 to-teal-500"
                  />
                  <MetricCard 
                    icon={<Cloud className="w-6 h-6" />} 
                    title="Precipitation" 
                    value={weeklyPrediction.precipitationSum} 
                    unit="mm"
                    color="from-slate-500 to-blue-500"
                  />
                  <MetricCard 
                    icon={<Thermometer className="w-6 h-6" />} 
                    title="Avg Temperature" 
                    value={weeklyPrediction.tempMean} 
                    unit="°C"
                    color="from-orange-500 to-red-500"
                  />
                </div>

                {/* Detailed Breakdown */}
                <div className="bg-slate-800/50 backdrop-blur-sm rounded-2xl p-8 border border-slate-700/50">
                  <h3 className="text-xl font-black text-white mb-6">📊 Weekly Aggregated Data</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <p className="text-slate-400 text-sm mb-2">Temperature Range</p>
                      <div className="flex items-end gap-2">
                        <div>
                          <p className="text-xs text-slate-500">Min</p>
                          <p className="text-2xl font-black text-cyan-400">{weeklyPrediction.tempMin}°</p>
                        </div>
                        <div className="flex-1 bg-gradient-to-r from-blue-500 to-red-500 h-8 rounded-lg"></div>
                        <div>
                          <p className="text-xs text-slate-500">Max</p>
                          <p className="text-2xl font-black text-red-400">{weeklyPrediction.tempMax}°</p>
                        </div>
                      </div>
                    </div>
                    <div>
                      <p className="text-slate-400 text-sm mb-2">Wind Direction</p>
                      <div className="flex items-center gap-4">
                        <div 
                          className="w-20 h-20 rounded-full border-4 border-slate-600 flex items-center justify-center relative"
                        >
                          <div 
                            className="w-2 h-8 bg-cyan-400 rounded-full absolute"
                            style={{ transform: `rotate(${weeklyPrediction.windDir}deg)` }}
                          ></div>
                        </div>
                        <div>
                          <p className="text-3xl font-black text-cyan-400">{weeklyPrediction.windDir}°</p>
                          <p className="text-slate-400 text-sm">Dominant Direction</p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* 5-Day Daily Forecast Timeline */}
                <div className="bg-slate-800/50 backdrop-blur-sm rounded-2xl p-8 border border-slate-700/50">
                  <h3 className="text-xl font-black text-white mb-6">📅 5-Day Daily Breakdown</h3>
                  <div className="grid grid-cols-5 gap-2">
                    {forecast.list.map((day, idx) => (
                      <div key={idx} className="bg-slate-700/50 rounded-lg p-3 text-center border border-slate-600/50 hover:border-cyan-500/50 transition-colors">
                        <p className="text-xs text-slate-400 font-semibold mb-2">
                          {new Date(day.dt_txt).toLocaleDateString('en-US', { weekday: 'short' })}
                        </p>
                        <p className="text-2xl font-black text-white mb-2">{day.main.temp.toFixed(1)}°</p>
                        <div className="flex items-center justify-center gap-1 text-xs">
                          <Cloud className="w-3 h-3 text-blue-400" />
                          <span className="text-slate-300">{day.main.humidity.toFixed(0)}%</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </>
            ) : null}
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="mt-16 pt-8 border-t border-slate-700/50 text-center text-slate-400 text-xs relative z-10">
        <p>🧂 Salt Production Weather Intelligence • ML-Powered Predictions • Updated: {new Date().toLocaleDateString()}</p>
      </div>
    </div>
  );
}

function MetricCard({ icon, title, value, unit, color }) {
  return (
    <div className={`bg-gradient-to-br ${color} rounded-xl p-6 text-white shadow-lg border border-white/20`}>
      <div className="flex items-start justify-between mb-4">
        <div className="opacity-80">{icon}</div>
        <span className="text-2xl font-black">{value}</span>
      </div>
      <p className="text-white/80 text-sm">{title}</p>
      <p className="text-white/60 text-xs mt-1">{unit}</p>
    </div>
  );
}