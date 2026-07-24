<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\File;

class DashboardController extends Controller
{
    public function index()
    {
        // Try the absolute container path first, then fallback to relative base_path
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
                'error' => 'Pipeline data file (glioma_analysis.json) not found in shared volume. Checked paths: ' . implode(', ', $possiblePaths)
            ]);
        }

        $jsonData = json_decode(File::get($jsonPath), true);

        return view('dashboard', [
            'data' => $jsonData,
            'error' => null
        ]);
    }
}
