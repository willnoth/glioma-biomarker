<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\File;
use Illuminate\Support\Facades\Process;

class DashboardController extends Controller
{
    public function index()
    {
        $possiblePaths = [
            '/app/shared/output/glioma_analysis.json',
            base_path('shared/output/glioma_analysis.json'),
            base_path('../shared/output/glioma_analysis.json'),
        ];

        $jsonPath = null;
        foreach ($possiblePaths as $path) {
            if (File::exists($path)) {
                $jsonPath = $path;
                break;
            }
        }

        if (!$jsonPath) {
            return view('dashboard', [
                'data' => null,
                'error' => 'Pipeline data file (glioma_analysis.json) not found in shared volume.'
            ]);
        }

        $jsonData = json_decode(File::get($jsonPath), true);

        return view('dashboard', [
            'data' => $jsonData,
            'error' => null
        ]);
    }

    public function runPipeline()
    {
        // Execute python script directly 
        $result = Process::run('python /app/python/pipeline.py');

        if ($result->failed()) {
            return response()->json([
                'success' => false,
                'message' => 'Pipeline execution failed: ' . $result->errorOutput()
            ], 500);
        }

        $jsonPath = '/app/shared/output/glioma_analysis.json';
        $newData = File::exists($jsonPath) ? json_decode(File::get($jsonPath), true) : null;

        return response()->json([
            'success' => true,
            'message' => 'Pipeline executed successfully!',
            'data' => $newData
        ]);
    }
}
