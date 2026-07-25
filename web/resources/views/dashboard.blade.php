<!DOCTYPE html>
<html lang="en" class="h-full bg-slate-900 text-slate-100">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Glioma Subtype Analysis Dashboard</title>

    {{-- Tailwind CSS & Alpine.js --}}
    @vite(['resources/css/app.css', 'resources/js/app.js'])
    <script defer src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js"></script>

    {{-- ApexCharts CDN for PCA & Survival Plots --}}
    <script src="https://cdn.jsdelivr.net/npm/apexcharts"></script>
</head>
<body class="h-full antialiased font-sans flex flex-col" x-data="dashboardData()">

    {{-- Top Navbar --}}
    <header class="border-b border-slate-800 bg-slate-950/50 backdrop-blur px-6 py-4 flex items-center justify-between">
        <div class="flex items-center space-x-3">
            <span class="text-2xl">🧬</span>
            <div>
                <h1 class="text-lg font-bold tracking-tight text-white">Glioma Biomarker Pipeline</h1>
                <p class="text-xs text-slate-400">RNA-Seq Subtype Classification & Survival Engine</p>
            </div>
        </div>

        <div class="flex items-center space-x-4">
            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Pipeline Output: Ready
            </span>

            {{-- Dynamic Re-run Pipeline Button --}}
            <button 
                @click="triggerPipeline" 
                :disabled="loading"
                class="inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold text-white transition bg-indigo-600 rounded-lg hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed shadow-sm">
                <svg x-show="loading" class="w-4 h-4 animate-spin" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <span x-text="loading ? 'Running Pipeline...' : 'Re-run Pipeline'"></span>
            </button>
        </div>
    </header>

    @if ($error)
        <main class="p-8 max-w-4xl mx-auto flex-1 flex items-center">
            <div class="bg-red-500/10 border border-red-500/20 rounded-xl p-6 text-red-300 w-full">
                <h2 class="text-lg font-semibold mb-2">Data Load Error</h2>
                <p class="text-sm text-red-400">{{ $error }}</p>
            </div>
        </main>
    @else
        <main class="flex-1 p-6 space-y-6 max-w-7xl mx-auto w-full">

            {{-- Status Message Toast/Alert --}}
            <template x-if="statusMessage">
                <div :class="isError ? 'bg-rose-500/10 border-rose-500/30 text-rose-400' : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'" 
                     class="p-4 border rounded-xl text-sm flex items-center justify-between transition-all">
                    <span x-text="statusMessage"></span>
                    <button @click="statusMessage = ''" class="hover:underline text-xs opacity-75">Dismiss</button>
                </div>
            </template>

            {{-- Summary Metric Cards --}}
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div class="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5">
                    <span class="text-xs font-medium text-slate-400 uppercase tracking-wider">Total Samples</span>
                    <div class="mt-2 text-3xl font-extrabold text-white" x-text="payload?.summary?.total_samples ?? 'N/A'"></div>
                </div>
                <div class="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5">
                    <span class="text-xs font-medium text-slate-400 uppercase tracking-wider">LGG / GBM Ratio</span>
                    <div class="mt-2 text-3xl font-extrabold text-indigo-400">
                        <span x-text="payload?.summary?.lgg_count ?? 0"></span>
                        <span class="text-slate-500 text-xl font-normal">/</span>
                        <span x-text="payload?.summary?.gbm_count ?? 0"></span>
                    </div>
                </div>
                <div class="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5">
                    <span class="text-xs font-medium text-slate-400 uppercase tracking-wider">ML Accuracy</span>
                    <div class="mt-2 text-3xl font-extrabold text-emerald-400" x-text="payload?.ml_classification?.accuracy ? (payload.ml_classification.accuracy * 100).toFixed(1) + '%' : 'N/A'"></div>
                </div>
                <div class="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5">
                    <span class="text-xs font-medium text-slate-400 uppercase tracking-wider">ROC-AUC Score</span>
                    <div class="mt-2 text-3xl font-extrabold text-cyan-400" x-text="payload?.ml_classification?.roc_auc ?? 'N/A'"></div>
                </div>
            </div>

            {{-- Main Charts Grid --}}
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">

                {{-- PCA Cluster Plot --}}
                <div class="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5 flex flex-col">
                    <div class="mb-4">
                        <h2 class="text-base font-semibold text-white">PCA Subtype Clustering</h2>
                        <p class="text-xs text-slate-400">Dimensionality reduction of top variable gene expression</p>
                    </div>
                    <div id="pcaChart" class="flex-1 min-h-[320px]"></div>
                </div>

                {{-- Kaplan-Meier Survival Curve --}}
                <div class="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5 flex flex-col">
                    <div class="mb-4">
                        <h2 class="text-base font-semibold text-white">Kaplan-Meier Survival Analysis</h2>
                        <p class="text-xs text-slate-400">Overall survival probabilities grouped by tumor subtype</p>
                    </div>
                    <div id="survivalChart" class="flex-1 min-h-[320px]"></div>
                </div>

            </div>

            {{-- Bottom Section: Top Feature Importances --}}
            <div class="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5">
                <h2 class="text-base font-semibold text-white mb-4">Top Predictive Biomarkers (Random Forest)</h2>
                <div class="grid grid-cols-2 md:grid-cols-5 gap-3">
                    <template x-for="gene in (payload?.ml_classification?.top_features || [])" :key="gene.gene">
                        <div class="bg-slate-900/60 border border-slate-800 rounded-lg p-3 flex justify-between items-center">
                            <span class="font-mono font-bold text-sm text-indigo-300" x-text="gene.gene"></span>
                            <span class="text-xs text-slate-400" x-text="(gene.importance * 100).toFixed(1) + '%'"></span>
                        </div>
                    </template>
                </div>
            </div>

        </main>
    @endif

    <script>
        function dashboardData() {
            return {
                payload: @json($data),
                loading: false,
                statusMessage: '',
                isError: false,
                pcaChart: null,
                survivalChart: null,

                init() {
                    if (!this.payload) return;
                    this.renderCharts();
                },

                async triggerPipeline() {
                    this.loading = true;
                    this.statusMessage = '';

                    try {
                        const response = await fetch('{{ route("pipeline.run") }}', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'X-CSRF-TOKEN': '{{ csrf_token() }}'
                            }
                        });

                        const res = await response.json();

                        if (!response.ok || !res.success) {
                            throw new Error(res.message || 'Pipeline execution failed.');
                        }

                        this.payload = res.data;
                        this.statusMessage = 'Pipeline executed successfully! Visuals updated.';
                        this.isError = false;

                        // Dynamically update the ApexCharts with fresh dataset
                        this.renderCharts();

                    } catch (err) {
                        this.statusMessage = err.message;
                        this.isError = true;
                    } finally {
                        this.loading = false;
                    }
                },

                renderCharts() {
                    this.renderPcaChart();
                    this.renderSurvivalChart();
                },

                renderPcaChart() {
                    const pcaResults = this.payload?.pca_results || [];

                    const lggData = pcaResults
                        .filter(item => item.subtype === 'LGG')
                        .map(item => [item.pc1, item.pc2]);

                    const gbmData = pcaResults
                        .filter(item => item.subtype === 'GBM')
                        .map(item => [item.pc1, item.pc2]);

                    const options = {
                        series: [
                            { name: 'LGG', data: lggData },
                            { name: 'GBM', data: gbmData }
                        ],
                        chart: { type: 'scatter', height: 320, background: 'transparent', toolbar: { show: false } },
                        colors: ['#818cf8', '#f43f5e'],
                        theme: { mode: 'dark' },
                        xaxis: { title: { text: 'PC 1' }, labels: { style: { colors: '#94a3b8' } } },
                        yaxis: { title: { text: 'PC 2' }, labels: { style: { colors: '#94a3b8' } } },
                        grid: { borderColor: '#334155' }
                    };

                    if (this.pcaChart) {
                        this.pcaChart.updateOptions(options);
                    } else {
                        this.pcaChart = new ApexCharts(document.querySelector("#pcaChart"), options);
                        this.pcaChart.render();
                    }
                },

                renderSurvivalChart() {
                    const survivalCurves = this.payload?.survival_analysis?.subtype_survival?.survival_curves || {};

                    const lggCurve = (survivalCurves.LGG || []).map(pt => [pt.month, pt.survival_probability]);
                    const gbmCurve = (survivalCurves.GBM || []).map(pt => [pt.month, pt.survival_probability]);

                    const options = {
                        series: [
                            { name: 'LGG Survival', data: lggCurve },
                            { name: 'GBM Survival', data: gbmCurve }
                        ],
                        chart: { type: 'line', height: 320, background: 'transparent', toolbar: { show: false } },
                        stroke: { curve: 'stepline', width: 2 },
                        colors: ['#818cf8', '#f43f5e'],
                        theme: { mode: 'dark' },
                        xaxis: { title: { text: 'Months' }, labels: { style: { colors: '#94a3b8' } } },
                        yaxis: { title: { text: 'Probability' }, max: 1.0, min: 0.0, labels: { style: { colors: '#94a3b8' } } },
                        grid: { borderColor: '#334155' }
                    };

                    if (this.survivalChart) {
                        this.survivalChart.updateOptions(options);
                    } else {
                        this.survivalChart = new ApexCharts(document.querySelector("#survivalChart"), options);
                        this.survivalChart.render();
                    }
                }
            }
        }
    </script>
</body>
</html>
