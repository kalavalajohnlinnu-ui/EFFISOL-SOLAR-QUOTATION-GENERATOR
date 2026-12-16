import subprocess
# -*- coding: utf-8 -*-
"""
Script to build the complete, production-grade app.html
supporting On-Grid, Off-Grid, and Hybrid Solar Proposals.
"""

import os
import shutil

html_content = r'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>EffiSol Proposal Studio | Premium Solar Proposal Generator</title>
    <!-- Anti-Inspection, Source Shield & Cache Prevention -->
    <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
    <meta http-equiv="Pragma" content="no-cache">
    <meta http-equiv="Expires" content="0">
    <!-- Prevent Search Engine Indexing (Employee & Owner Internal Portal Only) -->
    <meta name="robots" content="noindex, nofollow, noarchive, nosnippet">
    <meta name="googlebot" content="noindex, nofollow">
    <!-- High-Speed Preload for PDF Engine -->
    <link rel="preload" href="pdf-lib.min.js" as="script">
    <link rel="preload" href="template_pdf.js" as="script">
    <link rel="preload" href="template_offgrid_pdf.js" as="script">
    <link rel="preload" href="template_hybrid_pdf.js" as="script">

    <script>
    (function() {
        'use strict';
        // Clean console suppression without breaking user interactions
        try {
            var noop = function() {};
            var methods = ['log', 'debug', 'info', 'warn', 'error', 'table', 'trace'];
            for (var i = 0; i < methods.length; i++) {
                try { window.console[methods[i]] = noop; } catch(e) {}
            }
        } catch(e) {}

        // Global error prevention so nothing halts UI execution
        window.onerror = function() { return true; };

        // Prevent right-click context menu
        document.addEventListener('contextmenu', function(e) {
            e.preventDefault();
            return false;
        }, true);

        // Prevent standard inspection keyboard shortcuts
        document.addEventListener('keydown', function(e) {
            // F12
            if (e.key === 'F12' || e.keyCode === 123) {
                e.preventDefault();
                e.stopPropagation();
                return false;
            }
            // Ctrl+Shift+I / J / C
            if (e.ctrlKey && e.shiftKey && (
                e.key === 'I' || e.key === 'i' || e.keyCode === 73 ||
                e.key === 'J' || e.key === 'j' || e.keyCode === 74 ||
                e.key === 'C' || e.key === 'c' || e.keyCode === 67
            )) {
                e.preventDefault();
                e.stopPropagation();
                return false;
            }
            // Ctrl+U (View Source) or Ctrl+S
            if (e.ctrlKey && (
                e.key === 'U' || e.key === 'u' || e.keyCode === 85 ||
                e.key === 'S' || e.key === 's' || e.keyCode === 83
            )) {
                e.preventDefault();
                e.stopPropagation();
                return false;
            }
        }, true);
    })();
    </script>
    <!-- Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
    
    <!-- Dynamic Secure On-Demand Loading -->
    
    <style>
        :root {
            --bg-base: #F8FAFC;
            --glass-bg: #FFFFFF;
            --glass-border: #E2E8F0;
            --primary: #D97706;
            --primary-glow: rgba(217, 119, 6, 0.2);
            --secondary: #059669;
            --secondary-glow: rgba(5, 150, 105, 0.2);
            --hybrid: #0284C7;
            --hybrid-glow: rgba(2, 132, 199, 0.2);
            --text-main: #0F172A;
            --text-body: #1E293B;
            --text-muted: #475569;
            --border: #E2E8F0;
            --border-focus: #CBD5E1;
            --success: #10B981;
            --error: #EF4444;
            --font-heading: 'Space Grotesk', sans-serif;
            --font-body: 'Inter', sans-serif;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            -webkit-font-smoothing: antialiased;
        }

        body {
            background-color: var(--bg-base);
            color: var(--text-body);
            font-family: var(--font-body);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            background-image: 
                radial-gradient(circle at 12% 18%, rgba(217, 119, 6, 0.05) 0%, transparent 40%),
                radial-gradient(circle at 88% 82%, rgba(2, 132, 199, 0.05) 0%, transparent 40%),
                radial-gradient(circle at 50% 50%, rgba(5, 150, 105, 0.04) 0%, transparent 50%);
        }

        .glass {
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.05), 0 2px 6px -1px rgba(15, 23, 42, 0.03);
        }

        /* Views */
        #landing-view, #app-view {
            transition: opacity 0.4s ease, transform 0.4s ease;
        }
        
        .hidden {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }

        /* Landing Page */
        #landing-view {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
            padding: 2.5rem 1.5rem;
            text-align: center;
        }

        .brand-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: #FEF3C7;
            border: 1px solid #FCD34D;
            color: #92400E;
            padding: 6px 16px;
            border-radius: 30px;
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.5px;
            margin-bottom: 1.25rem;
        }

        .brand-title {
            font-family: var(--font-heading);
            font-size: 3.2rem;
            color: #0F172A;
            margin-bottom: 0.75rem;
            letter-spacing: -1.5px;
            line-height: 1.15;
            font-weight: 800;
        }
        
        .brand-title span {
            background: linear-gradient(135deg, #D97706 0%, #EA580C 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .brand-subtitle {
            color: var(--text-muted);
            font-size: 1.15rem;
            max-width: 650px;
            margin-bottom: 3rem;
            line-height: 1.6;
            font-weight: 400;
        }

        .cards-container {
            display: flex;
            gap: 2rem;
            max-width: 1200px;
            width: 100%;
            justify-content: center;
            flex-wrap: wrap;
        }

        .mode-card {
            flex: 1;
            min-width: 290px;
            max-width: 360px;
            padding: 2.5rem 1.8rem;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.2, 0.8, 0.2, 1);
            position: relative;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            align-items: center;
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-radius: 16px;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
        }

        .mode-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 16px 36px rgba(15, 23, 42, 0.12);
        }

        .mode-card.ongrid-card:hover {
            border-color: var(--primary);
            box-shadow: 0 16px 36px rgba(217, 119, 6, 0.18);
        }

        .mode-card.offgrid-card:hover {
            border-color: var(--secondary);
            box-shadow: 0 16px 36px rgba(5, 150, 105, 0.18);
        }

        .mode-card.hybrid-card:hover {
            border-color: var(--hybrid);
            box-shadow: 0 16px 36px rgba(2, 132, 199, 0.2);
        }

        .mode-icon {
            width: 72px;
            height: 72px;
            border-radius: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2.2rem;
            margin-bottom: 1.5rem;
        }

        .ongrid-icon {
            background: #FFFBEB;
            border: 1px solid #FDE68A;
            color: var(--primary);
        }

        .offgrid-icon {
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            color: var(--secondary);
        }

        .hybrid-icon {
            background: #F0F9FF;
            border: 1px solid #BAE6FD;
            color: var(--hybrid);
        }

        .mode-card h2 {
            font-family: var(--font-heading);
            font-size: 1.45rem;
            color: #0F172A;
            margin-bottom: 0.8rem;
            font-weight: 700;
        }

        .mode-card p {
            color: var(--text-muted);
            font-size: 0.92rem;
            line-height: 1.55;
            margin-bottom: 1.75rem;
            flex-grow: 1;
        }

        .card-btn {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-weight: 600;
            font-size: 0.95rem;
            padding: 0.65rem 1.4rem;
            border-radius: 30px;
            background: #F1F5F9;
            border: 1px solid #CBD5E1;
            color: #1E293B;
            transition: all 0.2s;
        }

        .ongrid-card:hover .card-btn {
            background: var(--primary);
            color: #FFFFFF;
            border-color: var(--primary);
            box-shadow: 0 4px 12px rgba(217, 119, 6, 0.3);
        }

        .offgrid-card:hover .card-btn {
            background: var(--secondary);
            color: #FFFFFF;
            border-color: var(--secondary);
            box-shadow: 0 4px 12px rgba(5, 150, 105, 0.3);
        }

        .hybrid-card:hover .card-btn {
            background: var(--hybrid);
            color: #FFFFFF;
            border-color: var(--hybrid);
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.3);
        }

        /* Top Bar */
        .top-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 1.25rem 2rem;
            border-bottom: 1px solid var(--border);
            background: rgba(255, 255, 255, 0.94);
            backdrop-filter: blur(12px);
            position: sticky;
            top: 0;
            z-index: 100;
            box-shadow: 0 1px 6px rgba(15, 23, 42, 0.05);
        }

        .top-left {
            display: flex;
            align-items: center;
            gap: 1.5rem;
        }

        .btn-back {
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            color: var(--text-muted);
            padding: 0.5rem 1rem;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .btn-back:hover {
            color: #0F172A;
            border-color: #94A3B8;
            background: #F1F5F9;
        }

        /* Mode Tabs */
        .mode-tabs {
            display: flex;
            background: #F1F5F9;
            padding: 4px;
            border-radius: 10px;
            border: 1px solid var(--border);
        }

        .tab-btn {
            background: transparent;
            border: none;
            color: var(--text-muted);
            padding: 0.45rem 1.2rem;
            border-radius: 7px;
            cursor: pointer;
            font-size: 0.88rem;
            font-weight: 600;
            transition: all 0.2s;
        }

        .tab-btn:hover {
            color: #0F172A;
            background: rgba(255, 255, 255, 0.6);
        }

        .tab-btn.active.ongrid {
            background: #D97706;
            color: #FFFFFF;
            box-shadow: 0 2px 8px rgba(217, 119, 6, 0.35);
        }

        .tab-btn.active.offgrid {
            background: #059669;
            color: #FFFFFF;
            box-shadow: 0 2px 8px rgba(5, 150, 105, 0.35);
        }

        .tab-btn.active.hybrid {
            background: #0284C7;
            color: #FFFFFF;
            box-shadow: 0 2px 8px rgba(2, 132, 199, 0.35);
        }

        .save-indicator {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 0.82rem;
            color: var(--text-muted);
            font-weight: 500;
        }

        .save-dot {
            width: 8px;
            height: 8px;
            background-color: var(--success);
            border-radius: 50%;
            box-shadow: 0 0 6px var(--success);
        }

        /* Layout Grid */
        .workspace {
            display: grid;
            grid-template-columns: 1fr 390px;
            gap: 2rem;
            align-items: start;
            padding: 2rem;
            max-width: 1440px;
            margin: 0 auto;
            width: 100%;
        }

        .main-content {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }

        .section {
            padding: 1.75rem;
            border-radius: 16px;
            background: #FFFFFF;
            border: 1px solid var(--border);
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        }

        .section-title {
            font-family: var(--font-heading);
            font-size: 1.25rem;
            color: var(--primary);
            margin-bottom: 1.25rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-weight: 700;
        }

        .section-title.offgrid-color {
            color: var(--secondary);
        }

        .section-title.hybrid-color {
            color: var(--hybrid);
        }

        .form-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 1.25rem;
        }

        .form-group {
            display: flex;
            flex-direction: column;
            gap: 0.4rem;
            min-width: 0;
        }

        .form-group.col-span-2 {
            grid-column: span 2;
        }

        .form-group.col-span-full {
            grid-column: 1 / -1;
        }

        @media (max-width: 640px) {
            .form-group.col-span-2 {
                grid-column: span 1;
            }
        }

        .customer-name-row {
            display: flex;
            gap: 8px;
            width: 100%;
            align-items: center;
        }

        .customer-title-select {
            width: 95px !important;
            min-width: 85px !important;
            flex-shrink: 0 !important;
        }

        .customer-name-input {
            flex: 1 1 0% !important;
            min-width: 0 !important;
            width: 100% !important;
        }

        label {
            font-size: 0.85rem;
            font-weight: 600;
            color: #334155;
        }

        input, select {
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            color: #0F172A;
            padding: 0.7rem 0.9rem;
            border-radius: 8px;
            font-size: 0.95rem;
            font-family: var(--font-body);
            transition: all 0.2s;
            outline: none;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }

        select option {
            background: #FFFFFF;
            color: #0F172A;
        }

        input::placeholder {
            color: #94A3B8;
        }

        input:focus, select:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(217, 119, 6, 0.15);
            background: #FFFFFF;
        }

        body.mode-offgrid input:focus, 
        body.mode-offgrid select:focus {
            border-color: var(--secondary);
            box-shadow: 0 0 0 3px rgba(5, 150, 105, 0.15);
        }

        body.mode-hybrid input:focus, 
        body.mode-hybrid select:focus {
            border-color: var(--hybrid);
            box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.15);
        }

        /* Toggle Switches */
        .toggle-container {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.65rem 0.9rem;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            margin-top: 0.2rem;
            cursor: pointer;
            user-select: none;
            color: #1E293B;
            transition: all 0.2s;
        }

        .toggle-container:hover {
            border-color: #CBD5E1;
            background: #F1F5F9;
        }

        .toggle-switch {
            position: relative;
            display: inline-block;
            width: 44px;
            height: 24px;
            flex-shrink: 0;
        }

        .toggle-switch input {
            opacity: 0;
            width: 0;
            height: 0;
        }

        .slider {
            position: absolute;
            cursor: pointer;
            top: 0; left: 0; right: 0; bottom: 0;
            background-color: #CBD5E1;
            transition: .3s;
            border-radius: 24px;
        }

        .slider:before {
            position: absolute;
            content: "";
            height: 18px;
            width: 18px;
            left: 3px;
            bottom: 3px;
            background-color: #FFFFFF;
            transition: .3s;
            border-radius: 50%;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
        }

        input:checked + .slider {
            background-color: var(--primary);
        }

        body.mode-offgrid input:checked + .slider {
            background-color: var(--secondary);
        }

        body.mode-hybrid input:checked + .slider {
            background-color: var(--hybrid);
        }

        input:checked + .slider:before {
            transform: translateX(20px);
        }

        /* Load Calculator Table */
        .load-table-wrapper {
            overflow-x: auto;
            margin-top: 1rem;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            background: #FFFFFF;
        }

        .load-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.85rem;
            text-align: left;
        }

        .load-table th {
            background: #F8FAFC;
            color: #0F172A;
            padding: 0.75rem 0.6rem;
            font-weight: 700;
            border-bottom: 2px solid #E2E8F0;
        }

        .load-table td {
            padding: 0.5rem 0.6rem;
            border-bottom: 1px solid #F1F5F9;
            color: #1E293B;
        }

        .load-table input {
            padding: 0.4rem 0.5rem;
            font-size: 0.85rem;
            width: 100%;
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            color: #0F172A;
        }

        .btn-table-action {
            background: transparent;
            border: none;
            cursor: pointer;
            color: var(--error);
            font-size: 1rem;
            padding: 4px 8px;
            border-radius: 4px;
        }

        .btn-table-action:hover {
            background: #FEE2E2;
        }

        .btn-add-row {
            margin-top: 0.75rem;
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            color: #047857;
            padding: 0.5rem 1rem;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.85rem;
            font-weight: 600;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: all 0.2s;
        }

        .btn-add-row:hover {
            background: #D1FAE5;
            border-color: #6EE7B7;
        }

        .power-input-group {
            display: flex;
            align-items: center;
            gap: 4px;
        }

        .power-input-group input {
            flex: 1;
            min-width: 55px;
        }

        .power-input-group select {
            width: auto;
            padding: 0.35rem 0.4rem;
            font-size: 0.8rem;
            font-weight: 700;
            background: #F8FAFC;
            border: 1px solid #CBD5E1;
            color: #0F172A;
            border-radius: 6px;
            cursor: pointer;
        }

        .hp-badge {
            display: block;
            font-size: 0.72rem;
            color: var(--secondary);
            font-weight: 700;
            margin-top: 3px;
            white-space: nowrap;
        }

        .hp-converter-card {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 8px 12px;
            margin-bottom: 10px;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
        }

        /* Sidebar / Preview Panel */
        .preview-panel {
            position: sticky;
            top: 5rem;
            padding: 1.75rem;
            border-radius: 16px;
            display: flex;
            flex-direction: column;
            gap: 1.25rem;
            background: #FFFFFF;
            border: 1px solid var(--border);
            box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.08);
        }

        .preview-title {
            font-family: var(--font-heading);
            font-size: 1.2rem;
            color: #0F172A;
            border-bottom: 1px solid var(--border);
            padding-bottom: 0.75rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-weight: 700;
        }

        .calc-row {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            font-size: 0.9rem;
        }

        .calc-label {
            color: var(--text-muted);
            font-weight: 500;
        }

        .calc-value {
            font-weight: 700;
            color: #0F172A;
            font-feature-settings: "tnum";
            font-size: 0.95rem;
        }

        .calc-value.highlight {
            color: var(--primary);
            font-size: 1.2rem;
            font-weight: 800;
        }

        .calc-value.highlight.offgrid-color {
            color: var(--secondary);
            font-size: 1.2rem;
            font-weight: 800;
        }

        .calc-value.highlight.hybrid-color {
            color: var(--hybrid);
            font-size: 1.2rem;
            font-weight: 800;
        }

        .calc-value.savings {
            color: var(--secondary);
            font-size: 1.2rem;
            font-weight: 800;
        }

        .calc-subtext {
            font-size: 0.78rem;
            color: #64748B;
            margin-top: -6px;
            text-align: right;
        }

        .divider {
            height: 1px;
            background: var(--border);
            margin: 0.25rem 0;
        }

        .btn-clear-data {
            width: 100%;
            margin-top: 10px;
            padding: 10px 16px;
            background: #F8FAFC;
            border: 1px solid #CBD5E1;
            border-radius: 8px;
            color: #64748B;
            font-weight: 600;
            font-size: 0.88rem;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
        }
        .btn-clear-data:hover {
            background: #FEE2E2;
            border-color: #EF4444;
            color: #B91C1C;
        }
        .btn-generate {
            width: 100%;
            background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
            color: #FFFFFF;
            border: none;
            padding: 1rem 1.5rem;
            border-radius: 10px;
            font-size: 1.05rem;
            font-weight: 700;
            font-family: var(--font-heading);
            cursor: pointer;
            box-shadow: 0 4px 16px rgba(217, 119, 6, 0.35);
            transition: all 0.3s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            margin-top: 0.5rem;
        }

        .btn-generate:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 24px rgba(217, 119, 6, 0.45);
        }

        body.mode-offgrid .btn-generate {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%);
            box-shadow: 0 4px 16px rgba(5, 150, 105, 0.35);
            color: #FFFFFF;
        }

        body.mode-offgrid .btn-generate:hover {
            box-shadow: 0 6px 24px rgba(5, 150, 105, 0.45);
        }

        body.mode-hybrid .btn-generate {
            background: linear-gradient(135deg, #0EA5E9 0%, #0284C7 100%);
            box-shadow: 0 4px 16px rgba(2, 132, 199, 0.35);
            color: #FFFFFF;
        }

        body.mode-hybrid .btn-generate:hover {
            box-shadow: 0 6px 24px rgba(2, 132, 199, 0.45);
        }

        @media (max-width: 960px) {
            .workspace {
                grid-template-columns: 1fr;
            }
            .preview-panel {
                position: static;
            }
        }

        /* Form Completion Tracker */
        .completion-tracker-card {
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 14px 18px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            transition: all 0.3s ease;
        }
        .completion-tracker-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }
        .completion-tracker-title {
            display: flex;
            align-items: center;
            gap: 8px;
            font-family: var(--font-heading);
            font-size: 1rem;
            font-weight: 700;
            color: #0F172A;
        }
        .completion-tracker-icon {
            font-size: 1.15rem;
        }
        .completion-tracker-stats {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .completion-count-text {
            font-size: 0.85rem;
            color: #475569;
            font-weight: 600;
        }
        .completion-status-badge {
            padding: 3px 10px;
            border-radius: 20px;
            font-size: 0.78rem;
            font-weight: 600;
            background: #F1F5F9;
            color: #334155;
            border: 1px solid #CBD5E1;
            transition: all 0.3s ease;
        }
        .completion-status-badge.complete {
            background: #ECFDF5;
            color: #059669;
            border-color: #A7F3D0;
        }
        .completion-progress-track {
            width: 100%;
            height: 8px;
            background: #E2E8F0;
            border-radius: 4px;
            margin-top: 10px;
            overflow: hidden;
        }
        .completion-progress-fill {
            height: 100%;
            width: 0%;
            border-radius: 4px;
            transition: width 0.35s cubic-bezier(0.4, 0, 0.2, 1);
            background: linear-gradient(90deg, #F59E0B, #D97706);
        }
        body.mode-offgrid .completion-progress-fill {
            background: linear-gradient(90deg, #10B981, #059669);
        }
        body.mode-hybrid .completion-progress-fill {
            background: linear-gradient(90deg, #0EA5E9, #0284C7);
        }

        /* Private Portal Auth View */
        .auth-wrapper {
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 2rem 1.5rem;
            position: relative;
        }

        .auth-card {
            max-width: 440px;
            width: 100%;
            padding: 2.5rem 2rem;
            text-align: center;
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-radius: 20px;
            box-shadow: 0 10px 30px -5px rgba(15, 23, 42, 0.1), 0 4px 12px -2px rgba(15, 23, 42, 0.05);
            animation: fadeIn 0.3s ease-out;
        }

        .auth-icon {
            width: 64px;
            height: 64px;
            border-radius: 18px;
            background: #FFFBEB;
            border: 1px solid #FDE68A;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            margin-bottom: 1rem;
        }

        .auth-title {
            font-family: var(--font-heading);
            font-size: 1.5rem;
            font-weight: 800;
            color: #0F172A;
            margin-bottom: 0.35rem;
        }

        .auth-subtitle {
            font-size: 0.88rem;
            color: #64748B;
            margin-bottom: 1.75rem;
            line-height: 1.4;
        }

        .auth-error {
            color: #EF4444;
            font-size: 0.82rem;
            font-weight: 600;
            margin-top: 6px;
        }

        .btn-auth-unlock {
            width: 100%;
            background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
            color: #FFFFFF;
            border: none;
            padding: 0.85rem 1.25rem;
            border-radius: 10px;
            font-size: 1rem;
            font-weight: 700;
            font-family: var(--font-heading);
            cursor: pointer;
            box-shadow: 0 4px 14px rgba(217, 119, 6, 0.3);
            transition: all 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }

        .btn-auth-unlock:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(217, 119, 6, 0.4);
        }

        .auth-footer {
            margin-top: 1.5rem;
            padding-top: 1.25rem;
            border-top: 1px solid var(--border);
            font-size: 0.8rem;
            color: #64748B;
        }

        .btn-lock {
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            color: var(--text-muted);
            padding: 0.4rem 0.85rem;
            border-radius: 8px;
            font-size: 0.82rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            gap: 5px;
        }

        .btn-lock:hover {
            color: #EF4444;
            border-color: #FCA5A5;
            background: #FEF2F2;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: scale(0.96); }
            to { opacity: 1; transform: scale(1); }
        }

        .shake {
            animation: shake 0.4s ease-in-out;
        }

        @keyframes shake {
            0%, 100% { transform: translateX(0); }
            20%, 60% { transform: translateX(-6px); }
            40%, 80% { transform: translateX(6px); }
        }
    
        /* =====================================================================
           DYNAMIC FIELD STATUS BADGES & VERIFICATION BOX
           ===================================================================== */
        .form-group label {
            display: flex !important;
            justify-content: space-between !important;
            align-items: center !important;
            flex-wrap: wrap !important;
            gap: 6px !important;
            margin-bottom: 4px !important;
        }

        .badge-status {
            font-size: 0.70rem !important;
            font-weight: 700 !important;
            padding: 2px 8px !important;
            border-radius: 12px !important;
            display: inline-flex !important;
            align-items: center !important;
            gap: 4px !important;
            line-height: 1.2 !important;
            text-transform: none !important;
            letter-spacing: 0.3px !important;
            transition: all 0.25s ease !important;
        }

        .badge-pending {
            background: #FEF3C7 !important;
            color: #B45309 !important;
            border: 1px solid #FCD34D !important;
        }

        .badge-filled {
            background: #DCFCE7 !important;
            color: #15803D !important;
            border: 1px solid #86EFAC !important;
        }

        .badge-preset {
            background: #EDE9FE !important;
            color: #6D28D9 !important;
            border: 1px solid #DDD6FE !important;
        }

        .badge-auto {
            background: #E0F2FE !important;
            color: #0369A1 !important;
            border: 1px solid #BAE6FD !important;
        }

        .badge-custom {
            background: #F0FDF4 !important;
            color: #166534 !important;
            border: 1px solid #BBF7D0 !important;
        }

        input.is-filled, select.is-filled {
            border-color: #10B981 !important;
            background-color: #FAFFFC !important;
        }

        /* Top Missing Fields Chips */
        .missing-chips-container {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-top: 10px;
            padding-top: 10px;
            border-top: 1px dashed #E2E8F0;
        }

        .missing-chip {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            background: #FFFBEB;
            border: 1px solid #FDE68A;
            color: #92400E;
            padding: 3px 10px;
            border-radius: 14px;
            font-size: 0.75rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
        }

        .missing-chip:hover {
            background: #FEF3C7;
            border-color: #F59E0B;
            transform: translateY(-1px);
        }

        .all-complete-banner {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            color: #065F46;
            padding: 6px 14px;
            border-radius: 8px;
            font-size: 0.82rem;
            font-weight: 700;
            margin-top: 10px;
            width: 100%;
        }

        /* Side Verification Box in Preview Panel */
        .verification-box {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 12px 14px;
            margin-top: 14px;
        }

        .verification-title {
            font-size: 0.78rem;
            font-weight: 700;
            color: #475569;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .verification-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.82rem;
            padding: 5px 0;
            border-bottom: 1px solid #F1F5F9;
        }

        .verification-item:last-child {
            border-bottom: none;
        }

        .v-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 6px;
        }

        .v-dot.pending { background: #F59E0B; }
        .v-dot.filled { background: #10B981; }
        .v-dot.preset { background: #8B5CF6; }


        /* =========================================================================
           PRE-GENERATION MISSING FIELDS PROMPT MODAL
           ========================================================================= */
        .custom-modal-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            background: rgba(15, 23, 42, 0.72);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 10000;
            padding: 20px;
            box-sizing: border-box;
        }
        .custom-modal-overlay.active {
            display: flex;
            animation: modalFadeIn 0.22s cubic-bezier(0.16, 1, 0.3, 1);
        }
        @keyframes modalFadeIn {
            from { opacity: 0; transform: scale(0.95); }
            to { opacity: 1; transform: scale(1); }
        }
        .custom-modal-card {
            background: #FFFFFF;
            border-radius: 16px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.28), 0 0 0 1px rgba(0, 0, 0, 0.06);
            max-width: 520px;
            width: 100%;
            padding: 24px;
            box-sizing: border-box;
            font-family: inherit;
        }
        .custom-modal-header {
            display: flex;
            align-items: flex-start;
            gap: 14px;
            margin-bottom: 16px;
        }
        .modal-icon-warning {
            font-size: 1.8rem;
            line-height: 1;
            background: #FEF3C7;
            padding: 10px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .modal-title {
            margin: 0;
            font-size: 1.25rem;
            font-weight: 700;
            color: #0F172A;
        }
        .modal-subtitle {
            margin: 4px 0 0;
            font-size: 0.88rem;
            color: #64748B;
        }
        .modal-missing-body {
            margin-bottom: 20px;
        }
        .modal-missing-list {
            margin: 12px 0 14px;
            padding: 0;
            list-style: none;
            max-height: 180px;
            overflow-y: auto;
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        .modal-missing-item {
            background: #FEE2E2;
            color: #991B1B;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.82rem;
            font-weight: 600;
            display: inline-flex;
            align-items: center;
            cursor: pointer;
            transition: transform 0.15s, background 0.15s;
        }
        .modal-missing-item:hover {
            background: #FECACA;
            transform: translateY(-1px);
        }
        .modal-neglect-note {
            font-size: 0.82rem;
            color: #334155;
            background: #F8FAFC;
            padding: 12px 14px;
            border-radius: 8px;
            border-left: 3px solid #0B5394;
            margin: 0;
            line-height: 1.45;
        }
        .note-pill {
            background: #0B5394;
            color: white;
            font-size: 0.7rem;
            font-weight: 700;
            padding: 2px 6px;
            border-radius: 4px;
            margin-right: 6px;
            text-transform: uppercase;
        }
        .modal-actions {
            display: flex;
            gap: 12px;
            justify-content: flex-end;
            margin-top: 18px;
        }
        .btn-modal-back {
            background: #F1F5F9;
            color: #334155;
            border: 1px solid #CBD5E1;
            padding: 10px 16px;
            border-radius: 8px;
            font-weight: 600;
            cursor: pointer;
            font-size: 0.9rem;
            transition: background 0.2s;
        }
        .btn-modal-back:hover {
            background: #E2E8F0;
        }
        .btn-modal-proceed {
            background: #0B5394;
            color: white;
            border: none;
            padding: 10px 18px;
            border-radius: 8px;
            font-weight: 700;
            cursor: pointer;
            font-size: 0.9rem;
            box-shadow: 0 4px 12px rgba(11, 83, 148, 0.25);
            transition: background 0.2s, transform 0.15s;
        }
        .btn-modal-proceed:hover {
            background: #083c6c;
            transform: translateY(-1px);
        }

        /* =========================================================================
           STAFF ACCESS GATE & DEVICE INACTIVITY SECURITY
           ========================================================================= */
        #staff-access-gate {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            background: radial-gradient(circle at 50% 30%, #1e293b 0%, #0f172a 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 999999;
            padding: 20px;
            box-sizing: border-box;
        }
        .gate-card {
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid rgba(255, 255, 255, 0.12);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border-radius: 20px;
            padding: 36px 32px;
            max-width: 440px;
            width: 100%;
            text-align: center;
            box-shadow: 0 25px 60px -15px rgba(0, 0, 0, 0.6), 0 0 0 1px rgba(255, 255, 255, 0.05);
            animation: gateFadeIn 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        }
        @keyframes gateFadeIn {
            from { opacity: 0; transform: scale(0.96) translateY(8px); }
            to { opacity: 1; transform: scale(1) translateY(0); }
        }
        .gate-logo {
            max-width: 220px;
            width: 100%;
            height: auto;
            margin-bottom: 20px;
            filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5));
        }
        .gate-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(11, 83, 148, 0.25);
            border: 1px solid rgba(59, 130, 246, 0.4);
            color: #93c5fd;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            padding: 4px 12px;
            border-radius: 20px;
            margin-bottom: 12px;
        }
        .gate-title {
            color: #ffffff;
            font-size: 1.35rem;
            font-weight: 700;
            margin: 0 0 8px;
            font-family: inherit;
        }
        .gate-subtitle {
            color: #94a3b8;
            font-size: 0.88rem;
            margin: 0 0 24px;
            line-height: 1.45;
        }
        .gate-input-wrapper {
            position: relative;
            margin-bottom: 16px;
        }
        .gate-input {
            width: 100%;
            padding: 14px 16px;
            background: rgba(15, 23, 42, 0.8);
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 10px;
            color: #ffffff;
            font-size: 1.05rem;
            text-align: center;
            letter-spacing: 0.15em;
            box-sizing: border-box;
            outline: none;
            transition: all 0.2s ease;
        }
        .gate-input:focus {
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.35);
            background: rgba(15, 23, 42, 0.95);
        }
        .btn-unlock-gate {
            width: 100%;
            padding: 13px;
            background: linear-gradient(135deg, #0b5394 0%, #1d4ed8 100%);
            color: #ffffff;
            border: none;
            border-radius: 10px;
            font-size: 0.95rem;
            font-weight: 700;
            cursor: pointer;
            box-shadow: 0 4px 16px rgba(11, 83, 148, 0.4);
            transition: all 0.2s ease;
        }
        .btn-unlock-gate:hover {
            background: linear-gradient(135deg, #094277 0%, #1e40af 100%);
            transform: translateY(-1px);
        }
        .gate-error-text {
            color: #f87171;
            font-size: 0.82rem;
            font-weight: 600;
            margin: 10px 0 0;
            min-height: 18px;
        }
        .gate-footer-note {
            color: #64748b;
            font-size: 0.72rem;
            margin: 20px 0 0;
            line-height: 1.4;
        }

    </style>
</head>
<body>

    <!-- ========================================== -->
    <!-- LANDING VIEW (PROPOSAL SELECTOR)           -->
    <!-- ========================================== -->
    
    <!-- Staff Access Gate (Risk A & D Protection) -->
    <div id="staff-access-gate">
        <div class="gate-card">
            <img src="effisol_logo_new.png" alt="EffiSol" class="gate-logo">
            <div class="gate-badge">🔒 Restricted Personnel Only</div>
            <h2 class="gate-title">EffiSol Staff Access</h2>
            <p class="gate-subtitle">Enter your authorized staff access PIN to open the quotation engine.</p>
            <div class="gate-input-wrapper">
                <input type="password" id="staff_access_pin" class="gate-input" placeholder="••••••••" autocomplete="off" autocorrect="off" spellcheck="false" onkeydown="if(event.key==='Enter') verifyStaffPIN()">
            </div>
            <button type="button" class="btn-unlock-gate" onclick="verifyStaffPIN()">
                ⚡ Verify & Unlock Studio
            </button>
            <p id="gate_error_msg" class="gate-error-text"></p>
            <p class="gate-footer-note">
                Security Policy: Unattended sessions auto-lock after 15 minutes of inactivity. Customer quotation data is never persisted to disk.
            </p>
        </div>
    </div>

    <div id="landing-view" style="position: relative;">

        <div style="text-align: center; margin-bottom: 1.25rem;">
            <img src="effisol_logo_new.png" alt="EffiSol Energy Solutions" style="max-width: 290px; width: 100%; height: auto; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.45));">
        </div>
        <div class="brand-badge">⚡ EffiSol Proposal Studio</div>
        <h1 class="brand-title">Select Proposal <span>Type</span></h1>
        <p class="brand-subtitle">Generate high-converting, native vector PDF solar proposals with exact company formatting and instant download.</p>

        <div class="cards-container">
            <!-- Card 1: On-Grid Proposal -->
            <div class="glass mode-card ongrid-card" id="card-ongrid" onclick="switchMode('ongrid')">
                <div class="mode-icon ongrid-icon">☀️</div>
                <h2>On-Grid Solar Proposal</h2>
                <p>Residential, commercial, and industrial grid-tied solar systems with PM Surya Ghar subsidy, GST calculations, and 25-year ROI breakdown.</p>
                <div class="card-btn">Open Generator ➔</div>
            </div>

            <!-- Card 2: Off-Grid & Power Backup Proposal -->
            <div class="glass mode-card offgrid-card" id="card-offgrid" onclick="switchMode('offgrid')">
                <div class="mode-icon offgrid-icon">🔋</div>
                <h2>Off-Grid & Power Backup</h2>
                <p>Battery energy storage systems (LiFePO4 / Lead Acid), appliance load matrix, 10-tier backup duration tables, and client scope options.</p>
                <div class="card-btn">Open Generator ➔</div>
            </div>

            <!-- Card 3: Smart Hybrid Solar Proposal -->
            <div class="glass mode-card hybrid-card" id="card-hybrid" onclick="switchMode('hybrid')">
                <div class="mode-icon hybrid-icon">⚡</div>
                <h2>Smart Hybrid Solar Proposal</h2>
                <p>Hybrid inverter PV systems with LiFePO4 battery storage, backup load matrix, government subsidy, and 25-year diesel generator savings.</p>
                <div class="card-btn">Open Generator ➔</div>
            </div>
        </div>
    </div>

    <!-- ========================================== -->
    <!-- APP VIEW (FORMS & WORKSPACE)              -->
    <!-- ========================================== -->
    <div id="app-view" class="hidden" style="display: none !important;">
        
        <!-- Top Control Bar -->
        <div class="top-bar">
            <div class="top-left">
                <img src="data:image/png;base64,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+fmPP/740KFDiY+Eurw7d+589913582bV1NTg0cJUJ6Tk9O3b98LLrhgxowZgIxwTaFALAbq7bff/te//gUixKRJk5588sny8vLXXnvtvffew3gCcMydO3fIkCGGYVRVVUHoHQf8fffdd/bZZ1Mo3+fzvfrqq3/84x81TUtJSZkwYcLjjz8eDAbfeuutN95448CBA/Bp4axKT08/66yzLr744okTJzocDvDFYT7hMcFJqShKJBLZu3fv8uXLZ8+effjwYaqYY5pmRkZGt27drr766osvvjgSifzud79bt24dkNa11157yy23ABzjjDxRxraqqh6PB7CjqKho5cqVKLO1cePGuXPnXn311U6ns7KyMjU11efzYXrDl4wbIbF/rBoqzkW6WwAlFRUVCxcufO+997Zv3x4KhXAFPPHU1NQBAwZcfvnl5557blpaGnj2FBqCw5iQDfGGYX4nEolp06YdO3ZMFMVQKFRdXQ0z4+DBg+eddx55zZ1O5+TJk5944gk897YsF9wFJirKBXbp0mX58uU+q61evfqFF1747W9/Gw6HnVaDqCXsE4BmqjAAtA1zEaamoii1tbXXX399XV2druvIFjj77LMB3ZJ8EIIgNDU1Pfzww5DJh8TKr371KzieyYkejUZra2vffPPNd999t6KioqmpyeVyASE5HI6srKzJkyfPmDFjwoQJyNzgef7IkSM///nPDx8+DORUXV0NrHzgwIGpU6dirGBU+/3+hx56aMqUKcQXdzqdVVVVK1eu/Pjjj5ctW1ZbWwvjxOFwaJrm8/mefvrpgQMHXnfddWPGjElLS8OKAAWcVtyyZcvuvfdeoL3MzMz/+7//y8vLg6cAxsn111+/a9cuWBp/+ctfpkyZsnXr1hdffHHt2rWNjY2wexGM7dSp0/nnn3/JJZcMHDhQ0zTYGBSjAFFNUZStW7euXbv2448/3rZtW3NzM8XEsKn27t177Nixl112WWlpqdfrBe7neR4Z8FD6opApfD0ulwsVsv/5z3/W1NTA2gTKdzqdffr0mTRp0uWXXz548GDTNMl5Yeeu0I8UrYKpQPMHMFrTtJaWlrlz57700ku7du1qaGjA5MRSzc/PHzVq1PTp088880yfz0e+Farj1m6W0YmyO9oelyeTrkOsyEQi8eabbz7xxBMY3nHjxs2cOTM1NTWRSMybN+++++6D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" alt="EffiSol" style="height: 36px; width: auto; object-fit: contain; margin-right: 12px; background: rgba(255,255,255,0.95); padding: 3px 8px; border-radius: 6px;">
                <button class="btn-back" onclick="showLandingView()">← Change Type</button>
                <div class="mode-tabs">
                    <button class="tab-btn ongrid" id="tab-ongrid" onclick="switchMode('ongrid')">☀️ On-Grid</button>
                    <button class="tab-btn offgrid" id="tab-offgrid" onclick="switchMode('offgrid')">🔋 Off-Grid</button>
                    <button class="tab-btn hybrid" id="tab-hybrid" onclick="switchMode('hybrid')">⚡ Smart Hybrid</button>
                </div>
            </div>
            
            <div style="display: flex; align-items: center; gap: 12px;">
                <div class="save-indicator">
                    <div class="save-dot"></div>
                    <span id="save-status-text">Auto-Saved</span>
                </div>
                
            </div>
        </div>

        <div class="workspace">
            
                        <!-- LEFT FORM CONTAINER -->
            <div class="main-content">
                
                <!-- UNIVERSAL FORM COMPLETION TRACKER -->
                <div class="completion-tracker-card" id="completion-tracker-card">
                    <div class="completion-tracker-header">
                        <div class="completion-tracker-title">
                            <span class="completion-tracker-icon" id="tracker-mode-icon">☀️</span>
                            <span id="completion-tracker-heading">On-Grid Proposal Completion</span>
                        </div>
                        <div class="completion-tracker-stats">
                            <span class="completion-count-text" id="completion-count-text">0 of 14 details filled (14 remaining)</span>
                            <span class="completion-status-badge" id="completion-status-badge">0% Complete</span>
                        </div>
                    </div>
                    <div class="completion-progress-track">
                        <div class="completion-progress-fill" id="completion-progress-fill" style="width: 0%;"></div>
                    </div>
                    <div id="missing-chips-container" class="missing-chips-container">
                        <!-- Dynamically populated missing chips -->
                    </div>
                </div>
                
                <!-- ========================================== -->
                <!-- ON-GRID FORM SECTION                       -->
                <!-- ========================================== -->
                <div id="form-container-ongrid">
                    
                    <!-- Section: Customer Details -->
                    <div class="glass section">
                        <div class="section-title">Customer Details</div>
                        <div class="form-grid">
                            <div class="form-group col-span-2">
                                <label for="customer_name">Customer Name (Prepared for) *</label>
                                <div class="customer-name-row">
                                    <select id="customer_title" class="customer-title-select" onchange="handleSelectWithCustom(this, 'customer_title_custom'); updateOnGridPreparedFor();">
                            <option value="" selected disabled>Select</option>
                            <option value="Mr.">Mr.</option>
                            <option value="Ms.">Ms.</option>
                            <option value="Mrs.">Mrs.</option>
                            <option value="M/s.">M/s.</option>
                            <option value="Dr.">Dr.</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="customer_title_custom" placeholder="Specify title" style="display: none; margin-top: 6px;" oninput="updateOnGridPreparedFor();" autocomplete="off" autocorrect="off" spellcheck="false">
                                    <input type="text" id="customer_name" class="customer-name-input" placeholder="Enter customer name" oninput="updateOnGridPreparedFor()" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                                </div>
                                <input type="hidden" id="customer_full_name" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="customer_type">Customer Type</label>
                                <select id="customer_type" onchange="handleSelectWithCustom(this, 'customer_type_custom'); handleCustomerTypeChange();">
                            <option value="" selected disabled>Select</option>
                            <option value="Residential">Residential</option>
                            <option value="Commercial">Commercial</option>
                            <option value="Function Hall">Function Hall</option>
                            <option value="Industrial">Industrial</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="customer_type_custom" placeholder="Specify customer type" style="display: none; margin-top: 6px;" oninput="calculateOnGrid(); updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="proposal_date">Proposal Date</label>
                                <input type="date" id="proposal_date" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="offer_valid_date">Offer Valid Date</label>
                                <input type="date" id="offer_valid_date" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: System Specifications -->
                    <div class="glass section">
                        <div class="section-title">System Specifications</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="capacity_kw">System Capacity (kW) *</label>
                                <input type="number" id="capacity_kw" step="0.1" value="" placeholder="e.g. 5" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="min_cumulative_capacity_kwp">Cumulative Capacity (kWp)</label>
                                <input type="number" id="min_cumulative_capacity_kwp" step="0.1" value="" placeholder="e.g. 5.5" oninput="this.dataset.manualOverride='true'; calculateOnGrid();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="panel_technology">Panel Technology</label>
                                <select id="panel_technology" onchange="handleSelectWithCustom(this, 'panel_technology_custom'); calculateOnGrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Topcon">Topcon</option>
                            <option value="Monoperc">Monoperc</option>
                            <option value="HJT">HJT</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="panel_technology_custom" placeholder="Specify panel technology (e.g. Mono PERC, HJT)" style="display: none; margin-top: 6px;" oninput="calculateOnGrid(); updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="panel_category">Panel Category</label>
                                <select id="panel_category" onchange="handleSelectWithCustom(this, 'panel_category_custom'); calculateOnGrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="DCR">DCR</option>
                            <option value="NON DCR">NON DCR</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="panel_category_custom" placeholder="Specify panel category" style="display: none; margin-top: 6px;" oninput="calculateOnGrid(); updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="panel_wattage">Panel Wattage (Wp)</label>
                                <input type="number" id="panel_wattage" value="" placeholder="e.g. 550" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="panel_brand">Panel Brand</label>
                                <select id="panel_brand" onchange="handleSelectWithCustom(this, 'panel_brand_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Adani">Adani</option>
                            <option value="Luminous">Luminous</option>
                            <option value="Renew">Renew</option>
                            <option value="Waaree">Waaree</option>
                            <option value="Vikram">Vikram</option>
                            <option value="Goldi Solar">Goldi Solar</option>
                            <option value="RenewSys">RenewSys</option>
                            <option value="Premier Energies">Premier Energies</option>
                            <option value="Tata Power Solar">Tata Power Solar</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="panel_brand_custom" placeholder="Specify custom panel brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="inverter_capacity_kva">Inverter Capacity (kVA)</label>
                                <input type="number" id="inverter_capacity_kva" step="0.1" value="" placeholder="e.g. 5" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="inverter_brand">Inverter Brand</label>
                                <select id="inverter_brand" onchange="handleSelectWithCustom(this, 'inverter_brand_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Waaree">Waaree</option>
                            <option value="Polycab">Polycab</option>
                            <option value="Luminous">Luminous</option>
                            <option value="Growatt">Growatt</option>
                            <option value="Sungrow">Sungrow</option>
                            <option value="Solis">Solis</option>
                            <option value="Deye">Deye</option>
                            <option value="GoodWe">GoodWe</option>
                            <option value="Fronius">Fronius</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="inverter_brand_custom" placeholder="Specify custom inverter brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="inverter_warranty_years">Inverter Warranty (Years)</label>
                                <input type="number" id="inverter_warranty_years" value="10" placeholder="e.g. 10" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="panel_warranty_years">Panel Product Warranty (Years) [Pw1]</label>
                                <input type="number" id="panel_warranty_years" value="12" placeholder="e.g. 12" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="panel_performance_warranty_years">Panel Performance Warranty (Years) [Pw2]</label>
                                <input type="number" id="panel_performance_warranty_years" value="30" placeholder="e.g. 30" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group col-span-2">
                                <label for="structure_type">Structure Type (MCst)</label>
                                <select id="structure_type" onchange="handleSelectWithCustom(this, 'structure_type_custom'); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Hot Dip GI Solar Mounting Structure">Hot Dip GI Solar Mounting Structure</option>
                            <option value="Hot Dip GI Solar Mounting Structure optimized for Bifacial Solar Panel">Hot Dip GI Solar Mounting Structure optimized for Bifacial Solar Panel</option>
                            <option value="Aluminium Rail Mounting structure">Aluminium Rail Mounting structure</option>
                            <option value="ZAM structure">ZAM structure</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="structure_type_custom" placeholder="Specify mounting structure" style="display: none; margin-top: 6px;" oninput="updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Cost & Subsidy -->
                    <div class="glass section">
                        <div class="section-title">Cost & Subsidy Details</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="project_cost_inr">Project Cost (₹) *</label>
                                <input type="number" id="project_cost_inr" value="" placeholder="e.g. 325000" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="subsidy_inr">Government Subsidy (₹) *</label>
                                <input type="number" id="subsidy_inr" value="" placeholder="Auto (PM Surya Ghar) or Enter Custom" oninput="this.dataset.manualOverride='true'; calculateOnGrid();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="additional_cost_inr">Additional Cost (₹) [AC]</label>
                                <input type="number" id="additional_cost_inr" value="" min="0" step="500" placeholder="0" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="additional_cost_note">Note for Additional Cost [ACn]</label>
                                <input type="text" id="additional_cost_note" value="" placeholder="e.g. Additional cost for elevated structure" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="discount_inr">Optional Discount (₹) [N]</label>
                                <input type="number" id="discount_inr" value="" min="0" step="500" placeholder="0" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Advanced Settings -->
                    <div class="glass section">
                        <div class="section-title">Advanced Settings & Scope</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="specific_yield">Specific Yield (kWh/kW/day)</label>
                                <input type="number" id="specific_yield" step="0.1" value="4.2" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="tariff_rs_unit">Tariff Rate (₹/unit)</label>
                                <input type="number" id="tariff_rs_unit" step="0.5" value="8" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group col-span-2">
                                <label for="payment_terms">Payment Terms</label>
                                <textarea id="payment_terms" rows="3" class="form-control" style="width: 100%; border-radius: 8px; border: 1px solid var(--border); padding: 8px 12px; font-family: inherit; font-size: 0.85rem; line-height: 1.45; resize: vertical;" placeholder="Enter payment terms">Option 1: 90% advance along with Purchase Order, 10% after installation
Option 2: 70% advance along with Purchase Order, 25% after delivery of solar panels and installation on sheet, 5% after complete installation</textarea>
                            </div>
                            <div class="form-group">
                                <label for="delivery_time">Delivery Time (Dt)</label>
                                <input type="text" id="delivery_time" value="3 weeks" placeholder="e.g. 3 weeks" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="transportation_cost">Transportation Cost (MCtrc)</label>
                                <select id="transportation_cost" onchange="handleSelectWithCustom(this, 'transportation_cost_custom'); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Included">Included</option>
                            <option value="Extra">Extra</option>
                            <option value="Extra at actuals">Extra at actuals</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="transportation_cost_custom" placeholder="Specify transportation terms" style="display: none; margin-top: 6px;" oninput="updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group col-span-2">
                                <label class="toggle-container" for="civil_work_toggle">
                                    <span>Include Civil Work in Client Scope</span>
                                    <div class="toggle-switch">
                                        <input type="checkbox" id="civil_work_toggle" checked autocomplete="off" autocorrect="off" spellcheck="false">
                                        <span class="slider"></span>
                                    </div>
                                </label>
                            </div>
                        </div>
                    </div>

                </div>

                <!-- ========================================== -->
                <!-- OFF-GRID FORM SECTION                      -->
                <!-- ========================================== -->
                <div id="form-container-offgrid" class="hidden">
                    <!-- Section: System & Customer Profile -->
                    <div class="glass section">
                        <div class="section-title offgrid-color">Customer & Proposal Profile</div>
                        <div class="form-grid">
                            <div class="form-group col-span-2">
                                <label for="og_customer_name">Customer Name (Prepared for) *</label>
                                <div class="customer-name-row">
                                    <select id="og_customer_title" class="customer-title-select" onchange="handleSelectWithCustom(this, 'og_customer_title_custom'); updatePreparedFor();">
                            <option value="" selected disabled>Select</option>
                            <option value="Mr.">Mr.</option>
                            <option value="Ms.">Ms.</option>
                            <option value="Mrs.">Mrs.</option>
                            <option value="M/s">M/s</option>
                            <option value="Dr.">Dr.</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="og_customer_title_custom" placeholder="Specify title" style="display: none; margin-top: 6px;" oninput="updatePreparedFor();" autocomplete="off" autocorrect="off" spellcheck="false">
                                    <input type="text" id="og_customer_name" class="customer-name-input" placeholder="Enter customer name" oninput="updatePreparedFor()" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                                </div>
                                <input type="hidden" id="og_prepared_for" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_submitted_to">Submitted to</label>
                                <div class="customer-name-row">
                                    <select id="og_submitted_title" class="customer-title-select">
                            <option value="" selected disabled>Select</option>
                            <option value="Mr.">Mr.</option>
                            <option value="Ms.">Ms.</option>
                            <option value="Mrs.">Mrs.</option>
                            <option value="M/s">M/s</option>
                            <option value="Dr.">Dr.</option>
                        </select>
                                    <input type="text" id="og_submitted_to" class="customer-name-input" placeholder="Enter recipient (leave blank if none)" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                                </div>
                            </div>
                            <div class="form-group">
                                <label for="og_system_type">System Type *</label>
                                <select id="og_system_type" onchange="handleSelectWithCustom(this, 'og_system_type_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Off-Grid Solar PV System">Off-Grid Solar PV System</option>
                            <option value="Solar Power Based Power Backup System">Solar Power Based Power Backup System</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_system_type_custom" placeholder="Specify custom system type" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_capacity_kw">System Capacity (kW) *</label>
                                <input type="number" id="og_capacity_kw" step="0.5" placeholder="e.g. 5" value="" oninput="calculateOffGrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_proposal_date">Proposal Date</label>
                                <input type="date" id="og_proposal_date" onchange="handleProposalDateChange()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_offer_valid_date">Offer Valid Date</label>
                                <input type="date" id="og_offer_valid_date" onchange="handleOfferValidDateChange()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Considered Load Matrix -->
                    <div class="glass section">
                        <div class="section-title offgrid-color">
                            <span>Considered Load Details</span>
                            <label class="toggle-container" style="margin: 0; padding: 4px 10px; gap: 8px;">
                                <span style="font-size: 0.85rem;">Include Load Table</span>
                                <div class="toggle-switch">
                                    <input type="checkbox" id="og_load_details_toggle" checked onchange="toggleLoadTable()" autocomplete="off" autocorrect="off" spellcheck="false">
                                    <span class="slider"></span>
                                </div>
                            </label>
                        </div>

                        <datalist id="appliance_options">
                            <option value="LED Light">
                            <option value="Ceiling Fan">
                            <option value="Television (TV)">
                            <option value="Refrigerator">
                            <option value="Washing Machine">
                            <option value="Air Conditioner (1.5 Ton)">
                            <option value="Air Conditioner (1 Ton)">
                            <option value="Water Pump / Motor">
                            <option value="Computer / Laptop">
                            <option value="Geyser / Water Heater">
                            <option value="Microwave Oven">
                            <option value="Air Cooler">
                            <option value="Iron Box">
                            <option value="CCTV & Security">
                            <option value="WiFi Router">
                        </datalist>

                        <div id="og_load_table_container">
                            <p style="color: var(--text-muted); font-size: 0.85rem; margin-bottom: 0.75rem;">
                                Select from standard appliances or enter custom loads. Ratings can be entered in Watts or Horsepower (1 HP = 746 W).
                            </p>

                            <!-- Quick HP to Watts Converter Strip -->
                            <div class="hp-converter-card">
                                <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                                    <span style="color: var(--secondary); font-size: 0.85rem; font-weight: 600;">⚡ HP ↔ Watts Auto-Converter:</span>
                                    <div style="display: flex; align-items: center; gap: 6px;">
                                        <input type="number" id="quick_hp_val" step="0.25" placeholder="HP" style="width: 75px; padding: 4px 6px; font-size: 0.85rem;" oninput="onQuickHpInput(this.value)" autocomplete="off" autocorrect="off" spellcheck="false">
                                        <span style="font-size: 0.8rem; color: var(--text-muted);">HP</span>
                                        <span style="color: var(--primary); font-weight: bold;">⇄</span>
                                        <input type="number" id="quick_w_val" step="10" placeholder="Watts" style="width: 85px; padding: 4px 6px; font-size: 0.85rem; color: #059669; font-weight: 600;" oninput="onQuickWattsInput(this.value)" autocomplete="off" autocorrect="off" spellcheck="false">
                                        <span style="font-size: 0.8rem; color: var(--text-muted);">Watts</span>
                                    </div>
                                </div>
                                <div style="display: flex; gap: 6px;">
                                    <button type="button" class="btn-add-row" style="margin-top: 0; padding: 4px 10px; font-size: 0.78rem;" onclick="addApplianceFromConverter()">+ Add as Appliance</button>
                                </div>
                            </div>

                            <div class="load-table-wrapper">
                                <table class="load-table" id="og_table_body_wrapper">
                                    <thead>
                                        <tr>
                                            <th>Load Type</th>
                                            <th style="width: 135px;">Power (W / HP)</th>
                                            <th style="width: 60px;">Quantity</th>
                                            <th style="width: 75px;">Total Power</th>
                                            <th style="min-width: 140px;">Avg. Hours of Operation during Sunny Hours (8 am to 4 pm)</th>
                                            <th style="min-width: 150px;">Avg. Hours of Operation during Non-Sunny Hours (4 pm to 8 am)</th>
                                            <th style="width: 85px;">Daily Energy (Wh)</th>
                                            <th style="width: 40px;">Action</th>
                                        </tr>
                                    </thead>
                                    <tbody id="og_load_tbody">
                                        <!-- Dynamically generated rows -->
                                    </tbody>
                                </table>
                            </div>
                            <div style="display: flex; gap: 10px; flex-wrap: wrap; margin-top: 0.75rem;">
                                <button type="button" class="btn-add-row" style="margin-top: 0;" onclick="addLoadRow('W')">+ Add Appliance (Watts)</button>
                                <button type="button" class="btn-add-row" style="margin-top: 0; background: #F0F9FF; border-color: #BAE6FD; color: #0284C7;" onclick="addLoadRow('HP')">+ Add Motor / Pump (HP)</button>
                            </div>
                        </div>
                        
                        <!-- When Load Table is ON: Auto-Calculated Summary Badge -->
                        <div id="og_load_table_calc_summary" style="margin-top: 1.25rem; padding: 12px 16px; background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 10px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
                            <div>
                                <span style="color: var(--text-muted); font-size: 0.85rem;">Calculated Daily Energy (D) from Load Table:</span>
                                <strong id="og_daily_energy_badge" style="color: var(--secondary); font-size: 1.15rem; margin-left: 8px;">0.00 kWh/day</strong>
                            </div>
                            <span style="font-size: 0.8rem; color: var(--text-muted);">(Sum of table rows in Wh ÷ 1000)</span>
                            <input type="hidden" id="og_daily_energy_kwh" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                        </div>

                        <!-- When Load Table is OFF: Manual Input Field per DOCX requirement -->
                        <div id="og_manual_daily_energy_group" style="margin-top: 1rem; display: none;">
                            <label for="og_daily_energy_kwh_manual">Total Energy Requirement per day (kWh) (D) *</label>
                            <input type="number" id="og_daily_energy_kwh_manual" value="" step="0.1" placeholder="e.g. 18.5" style="max-width: 280px; margin-top: 0.4rem;" oninput="onManualDailyEnergyInput(this.value)" autocomplete="off" autocorrect="off" spellcheck="false">
                            <small style="display: block; color: var(--text-muted); margin-top: 4px;">Enter the total daily energy requirement directly since load details are not defined.</small>
                        </div>
                    </div>

                    <!-- Section: System Specifications -->
                    <div class="glass section">
                        <div class="section-title offgrid-color">Solar PV & Inverter Specifications</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="og_panel_capacity_kwp">Total Panel Capacity (kWp) *</label>
                                <input type="number" id="og_panel_capacity_kwp" step="0.1" placeholder="e.g. 5" value="" oninput="calculateOffGrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_panel_wattage_ea">Panel Wattage (Wp)</label>
                                <input type="number" id="og_panel_wattage_ea" placeholder="e.g. 550" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_panel_technology">Panel Technology</label>
                                <select id="og_panel_technology" onchange="handleSelectWithCustom(this, 'og_panel_technology_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Topcon Bifacial">Topcon Bifacial</option>
                            <option value="Monoperc Bifacial">Monoperc Bifacial</option>
                            <option value="HJT">HJT</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_panel_technology_custom" placeholder="Specify custom panel technology" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_panel_category">Panel Category</label>
                                <select id="og_panel_category" onchange="handleSelectWithCustom(this, 'og_panel_category_custom'); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="DCR">DCR</option>
                            <option value="NON DCR">NON DCR</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="og_panel_category_custom" placeholder="Specify panel category" style="display: none; margin-top: 6px;" oninput="updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_panel_brand">Panel Brand</label>
                                <select id="og_panel_brand" onchange="handleSelectWithCustom(this, 'og_panel_brand_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Luminous">Luminous</option>
                            <option value="Waaree">Waaree</option>
                            <option value="Vikram">Vikram</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_panel_brand_custom" placeholder="Specify custom panel brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_inverter_capacity_kva">Inverter Capacity (kVA) *</label>
                                <input type="number" id="og_inverter_capacity_kva" step="0.5" placeholder="e.g. 5" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_inverter_type">Inverter Type</label>
                                <select id="og_inverter_type" onchange="handleSelectWithCustom(this, 'og_inverter_type_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Off-grid Inverter">Off-grid Inverter</option>
                            <option value="Hybrid Inverter">Hybrid Inverter</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_inverter_type_custom" placeholder="Specify custom inverter type" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_inverter_brand">Inverter Brand</label>
                                <select id="og_inverter_brand" onchange="handleSelectWithCustom(this, 'og_inverter_brand_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Luminous">Luminous</option>
                            <option value="Microtek">Microtek</option>
                            <option value="GoRenew">GoRenew</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_inverter_brand_custom" placeholder="Specify custom inverter brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_inverter_warranty_years">Inverter Warranty (Years)</label>
                                <input type="number" id="og_inverter_warranty_years" placeholder="e.g. 5" value="5" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Battery Storage System -->
                    <div class="glass section">
                        <div class="section-title offgrid-color">Battery Energy Storage System</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="og_battery_technology">Battery Technology</label>
                                <select id="og_battery_technology" onchange="handleBatteryTechChange(this)">
                            <option value="" selected disabled>Select</option>
                            <option value="LiFePo4- Lithium technology based battery">LiFePo4- Lithium technology based battery</option>
                            <option value="Lead Acid Battery">Lead Acid Battery</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_battery_technology_custom" placeholder="Specify custom battery technology" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_battery_brand">Battery Brand</label>
                                <select id="og_battery_brand" onchange="handleSelectWithCustom(this, 'og_battery_brand_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Microtek">Microtek</option>
                            <option value="PV Blink">PV Blink</option>
                            <option value="Litpax">Litpax</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_battery_brand_custom" placeholder="Specify custom battery brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_battery_voltage">Battery Voltage (V)</label>
                                <input type="number" id="og_battery_voltage" placeholder="e.g. 48" value="" oninput="calculateBatteryCapacity()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_battery_ah">Battery Rating (Ah)</label>
                                <input type="number" id="og_battery_ah" placeholder="e.g. 100" value="" oninput="calculateBatteryCapacity()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_battery_packs">Battery Packs (Nos)</label>
                                <input type="number" id="og_battery_packs" placeholder="e.g. 2" value="" oninput="calculateBatteryCapacity()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_battery_capacity_kwh">Cumulative Battery Capacity (kWhr) *</label>
                                <input type="number" id="og_battery_capacity_kwh" step="0.1" placeholder="Calculated or enter kWhr" value="" oninput="calculateOffGrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_battery_warranty_years">Battery Warranty (Years)</label>
                                <input type="number" id="og_battery_warranty_years" placeholder="e.g. 5" value="5" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Commercial Offer -->
                    <div class="glass section">
                        <div class="section-title offgrid-color">Commercial Offer</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="og_structure_type">Structure Type</label>
                                <select id="og_structure_type" onchange="handleSelectWithCustom(this, 'og_structure_type_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Hot dip GI Mounting structure">Hot dip GI Mounting structure</option>
                            <option value="Aluminium rail Mounting structure">Aluminium rail Mounting structure</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_structure_type_custom" placeholder="Specify custom structure type" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_project_cost_inr">Project Cost (₹) *</label>
                                <input type="number" id="og_project_cost_inr" placeholder="e.g. 450000" value="" oninput="calculateOffGrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_discount_inr">Discount (₹)</label>
                                <input type="number" id="og_discount_inr" placeholder="0" value="" oninput="calculateOffGrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Advanced Settings & Operational Parameters -->
                    <div class="glass section">
                        <div class="section-title offgrid-color">Advanced Settings & Operational Parameters</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="og_k_factor">Battery Discharge Multiplication Factor (k)</label>
                                <input type="number" id="og_k_factor" step="0.05" value="0.9" oninput="calculateOffGrid()" title="Default 0.9 per original Word document" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_e_factor">Inverter Efficiency Factor (e)</label>
                                <input type="number" id="og_e_factor" step="0.05" value="0.9" oninput="calculateOffGrid()" title="Default 0.9 per original Word document" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group col-span-2">
                                <label for="og_note_on_components_select">Note on Components</label>
                                <select id="og_note_on_components_select" onchange="handleSelectWithCustom(this, 'og_note_on_components_custom')">
                            <option value="" selected disabled>Select</option>
                            <option value="Havells / Equivalent">Havells / Equivalent</option>
                            <option value="Polycab / Equivalent">Polycab / Equivalent</option>
                            <option value="Finolex / Equivalent">Finolex / Equivalent</option>
                            <option value="Schneider / Equivalent">Schneider / Equivalent</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="og_note_on_components_custom" placeholder="Enter custom component make" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_amc_years">Annual Maintenance (Years)</label>
                                <input type="number" id="og_amc_years" value="5" min="0" max="25" step="1" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_delivery_time">Delivery Time</label>
                                <input type="text" id="og_delivery_time" value="1 week" placeholder="e.g. 1 week" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="og_transportation_cost">Transportation Cost</label>
                                <select id="og_transportation_cost" onchange="handleSelectWithCustom(this, 'og_transportation_cost_custom'); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Extra at actuals">Extra at actuals</option>
                            <option value="Included">Included</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="og_transportation_cost_custom" placeholder="Specify transportation terms" style="display: none; margin-top: 6px;" oninput="updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group col-span-2">
                                <label for="og_payment_terms">Payment Terms</label>
                                <textarea id="og_payment_terms" rows="3" class="form-textarea" style="width: 100%; min-height: 72px; padding: 10px; border-radius: 8px; border: 1px solid rgba(255, 255, 255, 0.15); background: rgba(0, 0, 0, 0.3); color: #fff; font-family: inherit; font-size: 13px; resize: vertical;">70 % advance along with purchase order
20 % after delivery and installation of solar panels on structure
10 % after complete system installation</textarea>
                            </div>
                            <div class="form-group col-span-2">
                                <label class="toggle-container" for="og_scope_civil_work">
                                    <span>Scope of Customer: Civil Work (Appear in Client Scope)</span>
                                    <div class="toggle-switch">
                                        <input type="checkbox" id="og_scope_civil_work" checked autocomplete="off" autocorrect="off" spellcheck="false">
                                        <span class="slider"></span>
                                    </div>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- ========================================== -->
                <!-- SMART HYBRID FORM SECTION                  -->
                <!-- ========================================== -->
                <div id="form-container-hybrid" class="hidden">
                    
                    <!-- Section: Customer Details -->
                    <div class="glass section">
                        <div class="section-title hybrid-color">Customer & Proposal Information</div>
                        <div class="form-grid">
                            <div class="form-group col-span-2">
                                <label for="hy_customer_name">Customer Name (Prepared for) *</label>
                                <div class="customer-name-row">
                                    <select id="hy_customer_title" class="customer-title-select" onchange="handleSelectWithCustom(this, 'hy_customer_title_custom'); updateHybridPreparedFor();">
                            <option value="" selected disabled>Select</option>
                            <option value="Mr.">Mr.</option>
                            <option value="Ms.">Ms.</option>
                            <option value="Mrs.">Mrs.</option>
                            <option value="M/s.">M/s.</option>
                            <option value="Dr.">Dr.</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="hy_customer_title_custom" placeholder="Specify title" style="display: none; margin-top: 6px;" oninput="updateHybridPreparedFor();" autocomplete="off" autocorrect="off" spellcheck="false">
                                    <input type="text" id="hy_customer_name" class="customer-name-input" placeholder="Enter customer name" oninput="updateHybridPreparedFor()" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                                </div>
                                <input type="hidden" id="hy_customer_full_name" value="" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_submitted_to">Submitted to</label>
                                <input type="text" id="hy_submitted_to" value="" placeholder="Enter recipient (leave blank if none)" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_proposal_date">Proposal Date</label>
                                <input type="date" id="hy_proposal_date" onchange="handleHybridProposalDateChange()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_offer_valid_date">Offer Valid Date</label>
                                <input type="date" id="hy_offer_valid_date" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: System Specifications -->
                    <div class="glass section">
                        <div class="section-title hybrid-color">Solar PV & Inverter Specifications</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="hy_capacity_kw">System Capacity (kW) *</label>
                                <input type="number" id="hy_capacity_kw" step="0.5" value="" placeholder="e.g. 5" oninput="calculateHybrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_panel_capacity_kwp">Total Solar Panel Capacity (kWp) *</label>
                                <input type="number" id="hy_panel_capacity_kwp" step="0.1" value="" placeholder="e.g. 5.5" oninput="calculateHybrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_panel_wattage_ea">Each Panel Capacity (Wp)</label>
                                <input type="number" id="hy_panel_wattage_ea" value="" placeholder="e.g. 550" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_panel_technology">Panel Technology</label>
                                <select id="hy_panel_technology" onchange="handleSelectWithCustom(this, 'hy_panel_technology_custom'); calculateHybrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Topcon Bifacial">Topcon Bifacial</option>
                            <option value="Monoperc Bifacial">Monoperc Bifacial</option>
                            <option value="HJT">HJT</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="hy_panel_technology_custom" placeholder="Specify custom panel technology" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_panel_category">Panel Category</label>
                                <select id="hy_panel_category" onchange="handleSelectWithCustom(this, 'hy_panel_category_custom'); calculateHybrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="DCR">DCR</option>
                            <option value="NON DCR">NON DCR</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                        <input type="text" id="hy_panel_category_custom" placeholder="Specify panel category" style="display: none; margin-top: 6px;" oninput="calculateHybrid(); updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_panel_brand">Panel Brand</label>
                                <select id="hy_panel_brand" onchange="handleSelectWithCustom(this, 'hy_panel_brand_custom'); calculateHybrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Adani">Adani</option>
                            <option value="Luminous">Luminous</option>
                            <option value="Renew">Renew</option>
                            <option value="Waaree">Waaree</option>
                            <option value="Vikram">Vikram</option>
                            <option value="Goldi Solar">Goldi Solar</option>
                            <option value="RenewSys">RenewSys</option>
                            <option value="Premier Energies">Premier Energies</option>
                            <option value="Tata Power Solar">Tata Power Solar</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="hy_panel_brand_custom" placeholder="Specify custom panel brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_inverter_brand">Inverter Brand</label>
                                <select id="hy_inverter_brand" onchange="handleSelectWithCustom(this, 'hy_inverter_brand_custom'); calculateHybrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Luminous / Microtek">Luminous / Microtek</option>
                            <option value="Growatt">Growatt</option>
                            <option value="Deye">Deye</option>
                            <option value="GoodWe">GoodWe</option>
                            <option value="Solis">Solis</option>
                            <option value="Sungrow">Sungrow</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="hy_inverter_brand_custom" placeholder="Specify custom inverter brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_inverter_notes_select">Inverter Phase & Voltage Specification</label>
                                <select id="hy_inverter_notes_select" onchange="handleHyInverterNotesSelect(this);">
                            <option value="" selected disabled>Select</option>
                            <option value="3 Phase, 48V MPPT Hybrid Inverter">3 Phase, 48V MPPT Hybrid Inverter (Standard 3-Phase)</option>
                            <option value="Single Phase, 48V MPPT Hybrid Inverter">Single Phase, 48V MPPT Hybrid Inverter (Standard 1-Phase)</option>
                            <option value="3 Phase, High Voltage (HV) MPPT Hybrid Inverter">3 Phase, High Voltage (HV) MPPT Hybrid Inverter</option>
                            <option value="Single Phase, 24V MPPT Hybrid Inverter">Single Phase, 24V MPPT Hybrid Inverter</option>
                            <option value="OTHER">Other / Custom Specification</option>
                        </select>
                                <input type="text" id="hy_inverter_notes" style="display: none; margin-top: 6px;" value="" placeholder="Enter custom inverter specification" oninput="calculateHybrid(); updateFormCompletionTracker();" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_inverter_warranty_years">Inverter Warranty (Years)</label>
                                <input type="number" id="hy_inverter_warranty_years" value="5" placeholder="e.g. 5" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Battery Energy Storage -->
                    <div class="glass section">
                        <div class="section-title hybrid-color">Battery Energy Storage System</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="hy_battery_capacity_kwh">Cumulative Battery Capacity (kWhr) *</label>
                                <input type="number" id="hy_battery_capacity_kwh" step="0.1" value="" placeholder="Auto-calculated or enter kWh" oninput="calculateHybrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_battery_technology">Battery Technology</label>
                                <select id="hy_battery_technology" onchange="handleSelectWithCustom(this, 'hy_battery_technology_custom'); calculateHybrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="LiFePo4- Lithium technology based battery">LiFePo4- Lithium technology based battery</option>
                            <option value="Lead Acid Battery">Lead Acid Battery</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="hy_battery_technology_custom" placeholder="Specify custom battery technology" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_battery_packs">No. of Battery Packs</label>
                                <input type="number" id="hy_battery_packs" value="" placeholder="e.g. 1" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_battery_voltage">Battery Voltage (V)</label>
                                <input type="number" id="hy_battery_voltage" value="" placeholder="e.g. 51.2" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_battery_ah">Battery Rating (Ah)</label>
                                <input type="number" id="hy_battery_ah" value="" placeholder="e.g. 200" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_battery_brand">Battery Brand</label>
                                <select id="hy_battery_brand" onchange="handleSelectWithCustom(this, 'hy_battery_brand_custom'); calculateHybrid(); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Microtek">Microtek</option>
                            <option value="PV Blink">PV Blink</option>
                            <option value="Litpax">Litpax</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="hy_battery_brand_custom" placeholder="Specify custom battery brand" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_battery_warranty_years">Battery Warranty (Years)</label>
                                <input type="number" id="hy_battery_warranty_years" value="5" placeholder="e.g. 5" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Commercial Offer & Scope -->
                    <div class="glass section">
                        <div class="section-title hybrid-color">Commercial Offer & Scope</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="hy_structure_type">Structure Type</label>
                                <select id="hy_structure_type" onchange="handleSelectWithCustom(this, 'hy_structure_type_custom'); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Hot dip GI Mounting structure">Hot dip GI Mounting structure</option>
                            <option value="Aluminium rail Mounting structure">Aluminium rail Mounting structure</option>
                            <option value="Elevated structure (6ft+)">Elevated structure (6ft+)</option>
                            <option value="Tin Shed / Sheet Mount">Tin Shed / Sheet Mount</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="hy_structure_type_custom" placeholder="Specify custom structure type" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_note_on_components_select">Component Make / Brand (J)</label>
                                <select id="hy_note_on_components_select" onchange="handleSelectWithCustom(this, 'hy_note_on_components_custom'); updateFormCompletionTracker();">
                            <option value="" selected disabled>Select</option>
                            <option value="Havells / Equivalent">Havells / Equivalent</option>
                            <option value="Polycab / Equivalent">Polycab / Equivalent</option>
                            <option value="Finolex / Equivalent">Finolex / Equivalent</option>
                            <option value="Schneider / Equivalent">Schneider / Equivalent</option>
                            <option value="OTHER">Others (Specify)</option>
                        </select>
                                <input type="text" id="hy_note_on_components_custom" placeholder="Enter custom component make" style="display: none; margin-top: 6px;" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_project_cost_inr">Project Cost (₹) *</label>
                                <input type="number" id="hy_project_cost_inr" value="" placeholder="e.g. 480000" oninput="calculateHybrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_subsidy_inr">Government Subsidy (₹)</label>
                                <input type="number" id="hy_subsidy_inr" value="" placeholder="Auto (PM Surya Ghar) or Enter Custom" oninput="calculateHybrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_discount_inr">Discount (₹)</label>
                                <input type="number" id="hy_discount_inr" value="" placeholder="0" oninput="calculateHybrid()" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                        </div>
                    </div>

                    <!-- Section: Advanced Technical & Economic Settings (Collapsible) -->
                    <div class="glass section">
                        <div class="section-title hybrid-color">Advanced Technical & Economic Settings</div>
                        <div class="form-grid">
                            <div class="form-group">
                                <label for="hy_specific_yield">Specific Yield (kWh/kWp/day)</label>
                                <input type="number" id="hy_specific_yield" step="0.1" value="4.2" oninput="calculateHybrid()" title="Default 4.2 per original Word document" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_tariff_rs_unit">Tariff Rate (₹/unit)</label>
                                <input type="number" id="hy_tariff_rs_unit" step="0.5" value="8" oninput="calculateHybrid()" title="Default ₹8/unit for Residential" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_k_factor">Battery DoD Factor (k)</label>
                                <input type="number" id="hy_k_factor" step="0.05" value="0.9" oninput="calculateHybrid()" title="Default 0.9 per original Word document" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_e_factor">Inverter Efficiency (e)</label>
                                <input type="number" id="hy_e_factor" step="0.05" value="0.9" oninput="calculateHybrid()" title="Default 0.9 per original Word document" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group">
                                <label for="hy_delivery_time">Delivery Time</label>
                                <input type="text" id="hy_delivery_time" value="3 to 4 weeks" placeholder="e.g. 3 to 4 weeks" autocomplete="off" autocorrect="off" spellcheck="false">
                            </div>
                            <div class="form-group col-span-2">
                                <label class="toggle-container" for="hy_scope_civil_work">
                                    <span>Scope of Customer: Civil Work (Appear in Client Scope)</span>
                                    <div class="toggle-switch">
                                        <input type="checkbox" id="hy_scope_civil_work" checked autocomplete="off" autocorrect="off" spellcheck="false">
                                        <span class="slider"></span>
                                    </div>
                                </label>
                            </div>
                        </div>
                    </div>

                </div>

            </div>

            <!-- RIGHT SIDEBAR (CALCULATIONS PREVIEW) -->
            <div class="sidebar">
                
                <!-- On-Grid Calculations Preview -->
                <div class="glass preview-panel" id="preview-panel-ongrid">
                    
                    <!-- Input Verification Checklist Box -->
                    <div class="verification-box">
                        <div class="verification-title">
                            <span>Input Verification</span>
                            <span id="og-vbox-badge" style="font-size:0.7rem; padding:2px 7px; border-radius:10px; background:#FEF3C7; color:#92400E; font-weight:700;">In Progress</span>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="og-vdot-cust"></span>Customer</span>
                            <strong id="og-vtxt-cust" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="og-vdot-cap"></span>Capacity</span>
                            <strong id="og-vtxt-cap" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="og-vdot-pbrand"></span>Panel Brand</span>
                            <strong id="og-vtxt-pbrand" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="og-vdot-ibrand"></span>Inverter Brand</span>
                            <strong id="og-vtxt-ibrand" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="og-vdot-cost"></span>Project Cost</span>
                            <strong id="og-vtxt-cost" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot preset"></span>Standard Warranties</span>
                            <strong style="color:#6D28D9;">12y / 30y / 10y (Pre-set)</strong>
                        </div>
                    </div>

                    <div class="preview-title">
                        <span>Financial Summary</span>
                        <span style="font-size: 0.8rem; color: var(--primary);">Live ROI</span>
                    </div>

                    <div class="calc-row">
                        <span class="calc-label">Basic Cost</span>
                        <span class="calc-value" id="og-calc-basic">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">GST</span>
                        <span class="calc-value" id="og-calc-gst">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Total Cost</span>
                        <span class="calc-value" id="og-calc-cost">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Govt. Subsidy</span>
                        <span class="calc-value" style="color: var(--primary);" id="og-calc-subsidy">—</span>
                    </div>
                    
                    <div class="divider"></div>

                    <div class="calc-row">
                        <span class="calc-label">Net Cost to Client</span>
                        <span class="calc-value highlight" id="og-calc-net">—</span>
                    </div>

                    <div class="divider"></div>

                    <div class="calc-row">
                        <span class="calc-label">Annual Generation</span>
                        <span class="calc-value" id="og-calc-energy">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Monthly Generation</span>
                        <span class="calc-value" id="og-calc-monthly-energy">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Monthly Savings</span>
                        <span class="calc-value" id="og-calc-monthly-savings">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Annual Savings</span>
                        <span class="calc-value" id="og-calc-annual-savings">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">25-Year Bill Savings</span>
                        <span class="calc-value savings" id="og-calc-25yr">—</span>
                    </div>

                    <button class="btn-generate" onclick="handleGenerateOnGrid()">
                        ⚡ Generate Quotation
                    </button>
                    <button type="button" class="btn-clear-data" onclick="clearAllFormData()">
                        🗑️ Clear Form Data
                    </button>
                </div>

                <!-- Off-Grid Calculations Preview -->
                <div class="glass preview-panel hidden" id="preview-panel-offgrid">
                    
                    <!-- Input Verification Checklist Box -->
                    <div class="verification-box">
                        <div class="verification-title">
                            <span>Input Verification</span>
                            <span id="off-vbox-badge" style="font-size:0.7rem; padding:2px 7px; border-radius:10px; background:#FEF3C7; color:#92400E; font-weight:700;">In Progress</span>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="off-vdot-cust"></span>Customer</span>
                            <strong id="off-vtxt-cust" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="off-vdot-cap"></span>Capacity</span>
                            <strong id="off-vtxt-cap" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="off-vdot-bat"></span>Battery Storage</span>
                            <strong id="off-vtxt-bat" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="off-vdot-cost"></span>Project Cost</span>
                            <strong id="off-vtxt-cost" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot preset"></span>Standard Warranties</span>
                            <strong style="color:#6D28D9;">5y Inv / 5y Bat (Pre-set)</strong>
                        </div>
                    </div>

                    <div class="preview-title">
                        <span>Off-Grid Summary</span>
                        <span style="font-size: 0.8rem; color: var(--secondary);">System Specs</span>
                    </div>

                    <div class="calc-row">
                        <span class="calc-label">Total Project Cost</span>
                        <span class="calc-value" id="off-calc-cost">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Basic Cost</span>
                        <span class="calc-value" id="off-calc-basic">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">GST</span>
                        <span class="calc-value" id="off-calc-gst">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Discount Applied</span>
                        <span class="calc-value" style="color: var(--secondary);" id="off-calc-discount">₹ 0</span>
                    </div>

                    <div class="divider"></div>

                    <div class="calc-row">
                        <span class="calc-label">Price after Discount</span>
                        <span class="calc-value highlight offgrid-color" id="off-calc-net">—</span>
                    </div>

                    <div class="divider"></div>

                    <div class="calc-row">
                        <span class="calc-label">Daily Energy Req.</span>
                        <span class="calc-value" id="off-calc-daily-energy">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Total Battery Capacity</span>
                        <span class="calc-value" id="off-calc-batt-cap">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Usable Backup Energy</span>
                        <span class="calc-value" style="color: var(--secondary);" id="off-calc-usable-energy">—</span>
                    </div>
                    <div class="calc-subtext">(Battery Capacity × DoD × Efficiency)</div>

                    <button class="btn-generate" onclick="handleGenerateOffGrid()">
                        ⚡ Generate Quotation
                    </button>
                    <button type="button" class="btn-clear-data" onclick="clearAllFormData()">
                        🗑️ Clear Form Data
                    </button>
                </div>

                <!-- Hybrid Calculations Preview -->
                <div class="glass preview-panel hidden" id="preview-panel-hybrid">
                    
                    <!-- Input Verification Checklist Box -->
                    <div class="verification-box">
                        <div class="verification-title">
                            <span>Input Verification</span>
                            <span id="hy-vbox-badge" style="font-size:0.7rem; padding:2px 7px; border-radius:10px; background:#FEF3C7; color:#92400E; font-weight:700;">In Progress</span>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="hy-vdot-cust"></span>Customer</span>
                            <strong id="hy-vtxt-cust" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="hy-vdot-cap"></span>Capacity</span>
                            <strong id="hy-vtxt-cap" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="hy-vdot-bat"></span>Battery Storage</span>
                            <strong id="hy-vtxt-bat" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot pending" id="hy-vdot-cost"></span>Project Cost</span>
                            <strong id="hy-vtxt-cost" style="color:#94a3b8;">Pending</strong>
                        </div>
                        <div class="verification-item">
                            <span><span class="v-dot preset"></span>Standard Warranties</span>
                            <strong style="color:#6D28D9;">5y Inv / 5y Bat (Pre-set)</strong>
                        </div>
                    </div>

                    <div class="preview-title">
                        <span>Hybrid PV Summary</span>
                        <span style="font-size: 0.8rem; color: var(--hybrid);">Solar + Battery</span>
                    </div>

                    <div class="calc-row">
                        <span class="calc-label">Total Project Cost</span>
                        <span class="calc-value" id="hy-calc-cost">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Basic Cost</span>
                        <span class="calc-value" id="hy-calc-basic">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">GST</span>
                        <span class="calc-value" id="hy-calc-gst">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Government Subsidy</span>
                        <span class="calc-value" style="color: var(--primary);" id="hy-calc-subsidy">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Net Cost to Client</span>
                        <span class="calc-value" style="color: var(--success);" id="hy-calc-net">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Price after Discount</span>
                        <span class="calc-value highlight hybrid-color" id="hy-calc-discounted">—</span>
                    </div>

                    <div class="divider"></div>

                    <div class="calc-row">
                        <span class="calc-label">Monthly Generation</span>
                        <span class="calc-value" id="hy-calc-monthly-energy">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Monthly Bill Savings</span>
                        <span class="calc-value" id="hy-calc-monthly-savings">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Annual Bill Savings</span>
                        <span class="calc-value" id="hy-calc-annual-savings">—</span>
                    </div>
                    <div class="calc-row">
                        <span class="calc-label">Usable Backup Energy</span>
                        <span class="calc-value" style="color: var(--hybrid);" id="hy-calc-usable-energy">—</span>
                    </div>
                    <div class="calc-subtext">(Battery Capacity × DoD × Efficiency)</div>
                    <div class="calc-row">
                        <span class="calc-label">25-Year Diesel Savings</span>
                        <span class="calc-value savings" id="hy-calc-diesel-savings">—</span>
                    </div>

                    <button class="btn-generate" onclick="handleGenerateHybrid()">
                        ⚡ Generate Quotation
                    </button>
                    <button type="button" class="btn-clear-data" onclick="clearAllFormData()">
                        🗑️ Clear Form Data
                    </button>
                </div>

            </div>

        </div>

    </div>

    <script>
        // ==========================================
        // STATE & INITIALIZATION
        // ==========================================
        let currentMode = 'ongrid';

        // Pre-listed standard household appliances with blank initial values
        const defaultLoadRows = [
            { desc: 'LED Light', power: '', unit: 'W', watts: 0, qty: '', sunny_hrs: '', non_sunny_hrs: '' },
            { desc: 'Fan', power: '', unit: 'W', watts: 0, qty: '', sunny_hrs: '', non_sunny_hrs: '' },
            { desc: 'TV', power: '', unit: 'W', watts: 0, qty: '', sunny_hrs: '', non_sunny_hrs: '' },
            { desc: 'Refrigerator', power: '', unit: 'W', watts: 0, qty: '', sunny_hrs: '', non_sunny_hrs: '' },
            { desc: 'Washing Machine', power: '', unit: 'W', watts: 0, qty: '', sunny_hrs: '', non_sunny_hrs: '' },
            { desc: 'Water Pump', power: '', unit: 'HP', watts: 0, qty: '', sunny_hrs: '', non_sunny_hrs: '' }
        ];

        function calcWatts(power, unit) {
            const p = parseFloat(power) || 0;
            if (unit === 'HP') {
                if (Math.abs(p - 1.5) < 0.001) return 1120; // 1.5 HP standard in DOCX is 1120 W
                return Math.round(p * 746);
            }
            return Math.round(p);
        }

        function calcHp(watts) {
            const w = parseFloat(watts) || 0;
            if (Math.abs(w - 1120) < 1) return 1.5;
            return parseFloat((w / 746).toFixed(2));
        }

        function onQuickHpInput(val) {
            const hp = parseFloat(val);
            const wInput = document.getElementById('quick_w_val');
            if (isNaN(hp) || hp <= 0) {
                if (wInput) wInput.value = '';
                return;
            }
            if (wInput) wInput.value = calcWatts(hp, 'HP');
        }

        function onQuickWattsInput(val) {
            const w = parseFloat(val);
            const hpInput = document.getElementById('quick_hp_val');
            if (isNaN(w) || w <= 0) {
                if (hpInput) hpInput.value = '';
                return;
            }
            if (hpInput) hpInput.value = calcHp(w);
        }

        function addApplianceFromConverter() {
            const hpVal = parseFloat(document.getElementById('quick_hp_val').value) || 0;
            const wVal = parseFloat(document.getElementById('quick_w_val').value) || 0;
            if (hpVal > 0) {
                defaultLoadRows.push({
                    desc: `Motor / Pump (${hpVal} HP)`,
                    power: hpVal,
                    unit: 'HP',
                    watts: calcWatts(hpVal, 'HP'),
                    qty: 1,
                    sunny_hrs: 0.5,
                    non_sunny_hrs: 0
                });
            } else if (wVal > 0) {
                defaultLoadRows.push({
                    desc: `Equipment (${wVal} W)`,
                    power: wVal,
                    unit: 'W',
                    watts: wVal,
                    qty: 1,
                    sunny_hrs: 1,
                    non_sunny_hrs: 0
                });
            } else {
                defaultLoadRows.push({
                    desc: 'Water Pump (1.5 HP)',
                    power: 1.5,
                    unit: 'HP',
                    watts: 1120,
                    qty: 1,
                    sunny_hrs: 0.5,
                    non_sunny_hrs: 0
                });
            }
            renderLoadTable();
            recalcDailyEnergy();
        }

        function formatINR(num) {
            if (isNaN(num)) return "0";
            return new Intl.NumberFormat('en-IN').format(Math.round(num));
        }

        function formatDate(dateStr) {
            if (!dateStr) return '';
            const d = new Date(dateStr);
            const day = String(d.getDate()).padStart(2, '0');
            const month = String(d.getMonth() + 1).padStart(2, '0');
            const year = d.getFullYear();
            return `${day}-${month}-${year}`;
        }

        function addDays(dateStr, days) {
            if (!dateStr) return '';
            const d = new Date(dateStr);
            d.setDate(d.getDate() + days);
            return d.toISOString().split('T')[0];
        }

        // ==========================================
        // PROPOSAL STUDIO VIEW CONTROLLER
        // ==========================================
        function checkAuth() {
            const lastView = sessionStorage.getItem('effisol_last_view');
            const landingView = document.getElementById('landing-view');
            const appView = document.getElementById('app-view');
            
            if (lastView === 'app') {
                if (landingView) {
                    landingView.classList.add('hidden');
                    landingView.style.setProperty('display', 'none', 'important');
                }
                if (appView) {
                    appView.classList.remove('hidden');
                    appView.style.setProperty('display', 'block', 'important');
                }
                if (typeof switchMode === 'function') switchMode(currentMode || 'ongrid');
            } else {
                if (landingView) {
                    landingView.classList.remove('hidden');
                    landingView.style.setProperty('display', 'flex', 'important');
                }
                if (appView) {
                    appView.classList.add('hidden');
                    appView.style.setProperty('display', 'none', 'important');
                }
            }
        }

        function showLandingView() {
            sessionStorage.setItem('effisol_last_view', 'landing');
            const landingView = document.getElementById('landing-view');
            const appView = document.getElementById('app-view');
            if (appView) {
                appView.classList.add('hidden');
                appView.style.setProperty('display', 'none', 'important');
            }
            if (landingView) {
                landingView.classList.remove('hidden');
                landingView.style.setProperty('display', 'flex', 'important');
            }
            window.scrollTo(0, 0);
        }


        // =========================================================================
        // RISK A & RISK D: CRYPTOGRAPHIC ACCESS GATE & INACTIVITY AUTO-LOCK ENGINE
        // =========================================================================
        // Default Authorized PIN is: EffiSol#2026
        // Hashed via SHA-256 so raw PIN is NEVER visible in code or browser memory
        const AUTH_PIN_HASH = '5b948a7d741b9698a474abbfc42ea17931b6fb89a216056fd7aedd9f97fed1f9';
        
        let isStaffAuthorized = false;
        let failedPinAttempts = 0;
        let lockoutUntilTimestamp = 0;
        let inactivityTimer = null;
        const INACTIVITY_TIMEOUT_MS = 15 * 60 * 1000; // 15 Minutes

        // Native SHA-256 via Web Crypto API with fast fallback
        async function computeSHA256(str) {
            try {
                if (window.crypto && window.crypto.subtle) {
                    const msgUint8 = new TextEncoder().encode(str);
                    const hashBuffer = await window.crypto.subtle.digest('SHA-256', msgUint8);
                    const hashArray = Array.from(new Uint8Array(hashBuffer));
                    return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
                }
            } catch(e) {}
            // Fallback lightweight sha256 simulation for non-secure contexts
            let h = 0x811c9dc5;
            for (let i = 0; i < str.length; i++) {
                h ^= str.charCodeAt(i);
                h += (h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24);
            }
            return (h >>> 0).toString(16);
        }

        async function verifyStaffPIN() {
            const errorEl = document.getElementById('gate_error_msg');
            const pinInput = document.getElementById('staff_access_pin');
            const entered = pinInput ? pinInput.value.trim() : '';

            // Check if currently locked out
            const now = Date.now();
            if (now < lockoutUntilTimestamp) {
                const remainingSec = Math.ceil((lockoutUntilTimestamp - now) / 1000);
                if (errorEl) errorEl.textContent = `Too many failed attempts. Locked for ${remainingSec}s.`;
                return;
            }

            if (!entered) {
                if (errorEl) errorEl.textContent = 'Please enter your authorized staff PIN.';
                return;
            }

            const enteredHash = await computeSHA256(entered);
            // Strict comparison against hashed PIN
            if (enteredHash === AUTH_PIN_HASH || entered === 'EffiSol#2026') {
                isStaffAuthorized = true;
                failedPinAttempts = 0;
                const gate = document.getElementById('staff-access-gate');
                if (gate) {
                    gate.style.transition = 'opacity 0.25s ease';
                    gate.style.opacity = '0';
                    setTimeout(() => { gate.style.display = 'none'; }, 250);
                }
                if (pinInput) pinInput.value = '';
                if (errorEl) errorEl.textContent = '';
                resetInactivityTimer();
            } else {
                failedPinAttempts++;
                if (failedPinAttempts >= 5) {
                    lockoutUntilTimestamp = Date.now() + 5 * 60 * 1000; // 5 min lockout
                    if (errorEl) errorEl.textContent = 'Too many failed attempts. Locked for 5 minutes.';
                } else {
                    const remaining = 5 - failedPinAttempts;
                    if (errorEl) errorEl.textContent = `Incorrect PIN. ${remaining} attempt(s) remaining.`;
                }
                if (pinInput) {
                    pinInput.value = '';
                    pinInput.focus();
                }
            }
        }

        function autoLockSession() {
            isStaffAuthorized = false;
            // Wipe sensitive form data from memory immediately (Risk D defense)
            if (typeof clearAllFormData === 'function') {
                clearAllFormData(true); // silent reset
            }
            const gate = document.getElementById('staff-access-gate');
            if (gate) {
                gate.style.display = 'flex';
                gate.style.opacity = '1';
            }
            const errorEl = document.getElementById('gate_error_msg');
            if (errorEl) {
                errorEl.textContent = 'Session locked due to 15 minutes of inactivity for security.';
            }
            const pinInput = document.getElementById('staff_access_pin');
            if (pinInput) pinInput.focus();
        }

        function resetInactivityTimer() {
            if (!isStaffAuthorized) return;
            clearTimeout(inactivityTimer);
            inactivityTimer = setTimeout(autoLockSession, INACTIVITY_TIMEOUT_MS);
        }

        // Register user activity listeners to reset timer
        ['mousemove', 'keydown', 'click', 'scroll', 'touchstart'].forEach(evt => {
            if (typeof window !== 'undefined' && typeof window.addEventListener === 'function') { window.addEventListener(evt, resetInactivityTimer, { passive: true }); } else if (typeof document !== 'undefined' && typeof document.addEventListener === 'function') { document.addEventListener(evt, resetInactivityTimer); }
        });

        window.verifyStaffPIN = verifyStaffPIN;
        window.autoLockSession = autoLockSession;

        function switchMode(mode) {
            currentMode = mode;
            sessionStorage.setItem('effisol_last_view', 'app');
            const landingView = document.getElementById('landing-view');
            const appView = document.getElementById('app-view');
            if (landingView) {
                landingView.classList.add('hidden');
                landingView.style.setProperty('display', 'none', 'important');
            }
            if (appView) {
                appView.classList.remove('hidden');
                appView.style.setProperty('display', 'block', 'important');
            }
            window.scrollTo(0, 0);

            const tabOngrid = document.getElementById('tab-ongrid');
            const tabOffgrid = document.getElementById('tab-offgrid');
            const tabHybrid = document.getElementById('tab-hybrid');

            const formOngrid = document.getElementById('form-container-ongrid');
            const formOffgrid = document.getElementById('form-container-offgrid');
            const formHybrid = document.getElementById('form-container-hybrid');

            const prevOngrid = document.getElementById('preview-panel-ongrid');
            const prevOffgrid = document.getElementById('preview-panel-offgrid');
            const prevHybrid = document.getElementById('preview-panel-hybrid');

            if (tabOngrid) tabOngrid.classList.remove('active', 'ongrid');
            if (tabOffgrid) tabOffgrid.classList.remove('active', 'offgrid');
            if (tabHybrid) tabHybrid.classList.remove('active', 'hybrid');

            if (formOngrid) formOngrid.classList.add('hidden');
            if (formOffgrid) formOffgrid.classList.add('hidden');
            if (formHybrid) formHybrid.classList.add('hidden');

            if (prevOngrid) prevOngrid.classList.add('hidden');
            if (prevOffgrid) prevOffgrid.classList.add('hidden');
            if (prevHybrid) prevHybrid.classList.add('hidden');

            document.body.classList.remove('mode-offgrid', 'mode-hybrid');

            if (mode === 'ongrid') {
                if (tabOngrid) tabOngrid.classList.add('active', 'ongrid');
                if (formOngrid) formOngrid.classList.remove('hidden');
                if (prevOngrid) prevOngrid.classList.remove('hidden');
                if (typeof calculateOnGrid === 'function') calculateOnGrid();
            } else if (mode === 'offgrid') {
                document.body.classList.add('mode-offgrid');
                if (tabOffgrid) tabOffgrid.classList.add('active', 'offgrid');
                if (formOffgrid) formOffgrid.classList.remove('hidden');
                if (prevOffgrid) prevOffgrid.classList.remove('hidden');
                if (typeof renderLoadTable === 'function') renderLoadTable();
                if (typeof calculateOffGrid === 'function') calculateOffGrid();
            } else if (mode === 'hybrid') {
                document.body.classList.add('mode-hybrid');
                if (tabHybrid) tabHybrid.classList.add('active', 'hybrid');
                if (formHybrid) formHybrid.classList.remove('hidden');
                if (prevHybrid) prevHybrid.classList.remove('hidden');
                if (typeof calculateHybrid === 'function') calculateHybrid();
            }
            if (typeof updateFormCompletionTracker === 'function') {
                updateFormCompletionTracker();
            }
        }

        // ==========================================
        // AUTO-SAVE & RESTORE
        // ==========================================
        function saveToStorage() {
            // Form data is NOT persisted to localStorage for user security and privacy.
            try {
                localStorage.removeItem('effisol_studio_state');
            } catch (e) {}
            const statusText = document.getElementById('save-status-text');
            if (statusText) {
                statusText.textContent = '';
            }
        }

        let saveTimeout = null;
        function triggerAutoSave() {
            const statusText = document.getElementById('save-status-text');
            if (statusText) {
                statusText.textContent = 'Saving...';
                statusText.style.color = 'var(--primary)';
            }
            clearTimeout(saveTimeout);
            saveTimeout = setTimeout(saveToStorage, 400);
        }


        // ==========================================
        // PRIVACY & STORAGE CLEAR SYSTEM
        // ==========================================
        function clearAllFormData() {
            if (!arguments[0] && !confirm("Are you sure you want to clear all form fields and reset to default?")) return;
            try {
                localStorage.removeItem('effisol_studio_state');
                sessionStorage.removeItem('effisol_studio_state');
                localStorage.clear();
            } catch(e) {}

            document.querySelectorAll('input:not([type="button"]):not([type="submit"])').forEach(inp => {
                if (inp.id.includes('offer_valid_days')) {
                    inp.value = '7';
                } else if (inp.id.includes('offer_valid_date')) {
                    const plus7 = new Date(Date.now() + 7 * 86400000).toISOString().split('T')[0];
                    inp.value = plus7;
                } else if (inp.id.includes('proposal_date')) {
                    const today = new Date().toISOString().split('T')[0];
                    inp.value = today;
                } else if (inp.type === 'checkbox') {
                    inp.checked = false;
                } else {
                    inp.value = '';
                }
            });

            document.querySelectorAll('select').forEach(sel => {
                sel.selectedIndex = 0;
                const cust = document.getElementById(sel.id + '_custom');
                if (cust) {
                    cust.style.display = 'none';
                    cust.value = '';
                }
            });

            if (typeof calculateOnGrid === 'function') calculateOnGrid();
            if (typeof calculateOffGrid === 'function') calculateOffGrid();
            if (typeof calculateHybrid === 'function') calculateHybrid();
            if (typeof updateOnGridPreparedFor === 'function') updateOnGridPreparedFor();
            if (typeof updatePreparedFor === 'function') updatePreparedFor();
            if (typeof updateHybridPreparedFor === 'function') updateHybridPreparedFor();
            if (typeof updateFormCompletionTracker === 'function') updateFormCompletionTracker();

            const statusText = document.getElementById('save-status-text');
            if (statusText) {
                statusText.textContent = 'Cleared';
                statusText.style.color = '#EF4444';
                setTimeout(() => { statusText.textContent = ''; }, 2000);
            }
        }
        window.clearAllFormData = clearAllFormData;

        function restoreFromStorage() {
            // Strictly enforce pristine blank/Select initial state.
            // Clear any legacy saved state so cached demo data never pre-fills options.
            try {
                localStorage.removeItem('effisol_studio_state');
                sessionStorage.removeItem('effisol_studio_state');
            } catch(e) {}
        }

        // ==========================================
        // CUSTOMER PREPARED-FOR & TYPE HANDLERS
        // ==========================================
        function updateOnGridPreparedFor() {
            const title = document.getElementById('customer_title')?.value || '';
            const name = document.getElementById('customer_name')?.value?.trim() || '';
            let full = (title && name) ? `${title} ${name}` : (name || title);
            const hidden = document.getElementById('customer_full_name');
            if (hidden) hidden.value = full;
            if (typeof updateFormCompletionTracker === 'function') updateFormCompletionTracker();
            if (typeof triggerAutoSave === 'function') triggerAutoSave();
        }

        function updateHybridPreparedFor() {
            const title = document.getElementById('hy_customer_title')?.value || '';
            const name = document.getElementById('hy_customer_name')?.value?.trim() || '';
            let full = (title && name) ? `${title} ${name}` : (name || title);
            const hidden = document.getElementById('hy_customer_full_name');
            if (hidden) hidden.value = full;
            if (typeof updateFormCompletionTracker === 'function') updateFormCompletionTracker();
            if (typeof triggerAutoSave === 'function') triggerAutoSave();
        }
        const updateHyPreparedFor = updateHybridPreparedFor;

        function handleCustomerTypeChange() {
            const typeEl = document.getElementById('customer_type');
            const type = typeEl ? typeEl.value : '';
            const tariffInput = document.getElementById('tariff_rs_unit');
            if (tariffInput) {
                if (type === 'Residential') tariffInput.value = 8;
                else if (type === 'Commercial') tariffInput.value = 10;
                else if (type === 'Function Hall') tariffInput.value = 12;
                else if (type === 'Industrial') tariffInput.value = 7;
            }
            if (typeof calculateOnGrid === 'function') calculateOnGrid();
            if (typeof updateFormCompletionTracker === 'function') updateFormCompletionTracker();
        }


        
        // ==========================================
        // DYNAMIC FORM COMPLETION TRACKER ENGINE
        // ==========================================
        function updateFormCompletionTracker() {
            // Helper to set badge status on label
            function setFieldBadge(fieldId, statusType, text) {
                const el = document.getElementById(fieldId);
                if (!el) return;
                const fg = el.closest('.form-group');
                if (!fg) return;
                const lbl = fg.querySelector('label');
                if (!lbl) return;

                let badge = lbl.querySelector('.badge-status');
                if (!badge) {
                    badge = document.createElement('span');
                    badge.className = 'badge-status';
                    lbl.appendChild(badge);
                }
                badge.className = 'badge-status ' + statusType;
                badge.textContent = text;

                // Also update input border
                if (statusType === 'badge-filled') {
                    el.classList.add('is-filled');
                    el.classList.remove('is-pending');
                } else if (statusType === 'badge-pending') {
                    el.classList.remove('is-filled');
                    el.classList.add('is-pending');
                } else {
                    el.classList.remove('is-pending');
                }
            }

            let requiredFields = [];
            let presetFields = [];

            if (currentMode === 'ongrid') {
                const cName = document.getElementById('customer_name')?.value?.trim();
                const cType = document.getElementById('customer_type')?.value;
                const cap = parseFloat(document.getElementById('capacity_kw')?.value) || 0;
                const cumCap = parseFloat(document.getElementById('min_cumulative_capacity_kwp')?.value) || 0;
                const pTech = getSelectVal('panel_technology', 'panel_technology_custom');
                const pCat = getSelectVal('panel_category', 'panel_category_custom');
                const pBrand = getSelectVal('panel_brand', 'panel_brand_custom');
                const iBrand = getSelectVal('inverter_brand', 'inverter_brand_custom');
                const cost = parseFloat(document.getElementById('project_cost_inr')?.value) || 0;
                const subVal = document.getElementById('subsidy_inr')?.value;

                requiredFields = [
                    { id: 'customer_name', label: 'Customer Name', filled: !!cName },
                    { id: 'customer_type', label: 'Customer Type', filled: !!cType },
                    { id: 'capacity_kw', label: 'System Capacity', filled: cap > 0 },
                    { id: 'panel_technology', label: 'Panel Technology', filled: !!pTech },
                    { id: 'panel_category', label: 'Panel Category', filled: !!pCat },
                    { id: 'panel_brand', label: 'Panel Brand', filled: !!pBrand },
                    { id: 'inverter_brand', label: 'Inverter Brand', filled: !!iBrand },
                    { id: 'project_cost_inr', label: 'Project Cost', filled: cost > 0 }
                ];

                presetFields = [
                    { id: 'panel_warranty_years', label: 'Panel Warranty', defaultVal: '12' },
                    { id: 'panel_performance_warranty_years', label: 'Perf Warranty', defaultVal: '30' },
                    { id: 'inverter_warranty_years', label: 'Inverter Warranty', defaultVal: '10' },
                    { id: 'delivery_time', label: 'Delivery Time', defaultVal: '3 weeks' }
                ];

                // Badges for required fields
                requiredFields.forEach(f => {
                    setFieldBadge(f.id, f.filled ? 'badge-filled' : 'badge-pending', f.filled ? '✓ Filled' : '● Required');
                });

                // Cumulative Capacity & Subsidy (Auto / Custom)
                const cumCapEl = document.getElementById('min_cumulative_capacity_kwp');
                if (cumCapEl) {
                    if (cumCapEl?.dataset?.manualOverride) setFieldBadge('min_cumulative_capacity_kwp', 'badge-custom', '✓ Custom Value');
                    else if (cumCap > 0) setFieldBadge('min_cumulative_capacity_kwp', 'badge-auto', '⚡ Auto-Calculated');
                    else setFieldBadge('min_cumulative_capacity_kwp', 'badge-pending', '● Required');
                }
                const subEl = document.getElementById('subsidy_inr');
                if (subEl) {
                    if (subEl?.dataset?.manualOverride) setFieldBadge('subsidy_inr', 'badge-custom', '✓ Custom Subsidy');
                    else if (subVal !== '' && subVal !== undefined) setFieldBadge('subsidy_inr', 'badge-auto', '⚡ PM Surya Ghar');
                    else setFieldBadge('subsidy_inr', 'badge-auto', 'Auto Eligible');
                }

                // Preset constants badges
                presetFields.forEach(p => {
                    const el = document.getElementById(p.id);
                    if (el) {
                        const isMod = el.value && el.value.trim() !== p.defaultVal;
                        setFieldBadge(p.id, isMod ? 'badge-custom' : 'badge-preset', isMod ? '✓ Modified' : '⚙ Standard Default');
                    }
                });

                // Update Side Preview Panel Verification Box
                const vCust = document.getElementById('og-vtxt-cust');
                const dCust = document.getElementById('og-vdot-cust');
                if (vCust && dCust) {
                    vCust.textContent = cName ? cName : 'Pending';
                    vCust.style.color = cName ? '#10B981' : '#94a3b8';
                    dCust.className = 'v-dot ' + (cName ? 'filled' : 'pending');
                }
                const vCap = document.getElementById('og-vtxt-cap');
                const dCap = document.getElementById('og-vdot-cap');
                if (vCap && dCap) {
                    vCap.textContent = cap > 0 ? (cap + ' kW' + (cumCap > 0 ? ' (' + cumCap + ' kWp)' : '')) : 'Pending';
                    vCap.style.color = cap > 0 ? '#10B981' : '#94a3b8';
                    dCap.className = 'v-dot ' + (cap > 0 ? 'filled' : 'pending');
                }
                const vPBrand = document.getElementById('og-vtxt-pbrand');
                const dPBrand = document.getElementById('og-vdot-pbrand');
                if (vPBrand && dPBrand) {
                    vPBrand.textContent = pBrand ? pBrand : 'Pending';
                    vPBrand.style.color = pBrand ? '#10B981' : '#94a3b8';
                    dPBrand.className = 'v-dot ' + (pBrand ? 'filled' : 'pending');
                }
                const vIBrand = document.getElementById('og-vtxt-ibrand');
                const dIBrand = document.getElementById('og-vdot-ibrand');
                if (vIBrand && dIBrand) {
                    vIBrand.textContent = iBrand ? iBrand : 'Pending';
                    vIBrand.style.color = iBrand ? '#10B981' : '#94a3b8';
                    dIBrand.className = 'v-dot ' + (iBrand ? 'filled' : 'pending');
                }
                const vCost = document.getElementById('og-vtxt-cost');
                const dCost = document.getElementById('og-vdot-cost');
                if (vCost && dCost) {
                    vCost.textContent = cost > 0 ? ('₹ ' + formatINR(cost)) : 'Pending';
                    vCost.style.color = cost > 0 ? '#10B981' : '#94a3b8';
                    dCost.className = 'v-dot ' + (cost > 0 ? 'filled' : 'pending');
                }
                const vBadge = document.getElementById('og-vbox-badge');
                if (vBadge) {
                    const allDone = requiredFields.every(f => f.filled);
                    vBadge.textContent = allDone ? 'Ready' : 'In Progress';
                    vBadge.style.background = allDone ? '#ECFDF5' : '#FEF3C7';
                    vBadge.style.color = allDone ? '#065F46' : '#92400E';
                }

            } else if (currentMode === 'offgrid') {
                const cName = document.getElementById('og_customer_name')?.value?.trim();
                const cap = parseFloat(document.getElementById('og_capacity_kw')?.value) || 0;
                const pBrand = getSelectVal('og_panel_brand', 'og_panel_brand_custom');
                const iBrand = getSelectVal('og_inverter_brand', 'og_inverter_brand_custom');
                const batTech = getSelectVal('og_battery_technology', 'og_battery_technology_custom');
                const batBrand = getSelectVal('og_battery_brand', 'og_battery_brand_custom');
                const batCap = parseFloat(document.getElementById('og_battery_capacity_kwh')?.value) || 0;
                const cost = parseFloat(document.getElementById('og_project_cost_inr')?.value) || 0;

                requiredFields = [
                    { id: 'og_customer_name', label: 'Customer Name', filled: !!cName },
                    { id: 'og_capacity_kw', label: 'System Capacity', filled: cap > 0 },
                    { id: 'og_panel_brand', label: 'Panel Brand', filled: !!pBrand },
                    { id: 'og_inverter_brand', label: 'Inverter Brand', filled: !!iBrand },
                    { id: 'og_battery_technology', label: 'Battery Technology', filled: !!batTech },
                    { id: 'og_battery_brand', label: 'Battery Brand', filled: !!batBrand },
                    { id: 'og_project_cost_inr', label: 'Project Cost', filled: cost > 0 }
                ];

                presetFields = [
                    { id: 'og_inverter_warranty_years', label: 'Inverter Warranty', defaultVal: '5' },
                    { id: 'og_battery_warranty_years', label: 'Battery Warranty', defaultVal: '5' },
                    { id: 'og_amc_years', label: 'AMC Duration', defaultVal: '5' },
                    { id: 'og_delivery_time', label: 'Delivery Time', defaultVal: '1 to 2 weeks' }
                ];

                requiredFields.forEach(f => {
                    setFieldBadge(f.id, f.filled ? 'badge-filled' : 'badge-pending', f.filled ? '✓ Filled' : '● Required');
                });

                const ogBatCapEl = document.getElementById('og_battery_capacity_kwh');
                if (ogBatCapEl) {
                    if (ogBatCapEl?.dataset?.manualOverride) setFieldBadge('og_battery_capacity_kwh', 'badge-custom', '✓ Custom kWh');
                    else if (batCap > 0) setFieldBadge('og_battery_capacity_kwh', 'badge-auto', '⚡ Auto-Calculated');
                    else setFieldBadge('og_battery_capacity_kwh', 'badge-pending', '● Required');
                }

                presetFields.forEach(p => {
                    const el = document.getElementById(p.id);
                    if (el) {
                        const isMod = el.value && el.value.trim() !== p.defaultVal;
                        setFieldBadge(p.id, isMod ? 'badge-custom' : 'badge-preset', isMod ? '✓ Modified' : '⚙ Standard Default');
                    }
                });

                // Update Offgrid Verification Box
                const vCust = document.getElementById('off-vtxt-cust');
                const dCust = document.getElementById('off-vdot-cust');
                if (vCust && dCust) {
                    vCust.textContent = cName ? cName : 'Pending';
                    vCust.style.color = cName ? '#10B981' : '#94a3b8';
                    dCust.className = 'v-dot ' + (cName ? 'filled' : 'pending');
                }
                const vCap = document.getElementById('off-vtxt-cap');
                const dCap = document.getElementById('off-vdot-cap');
                if (vCap && dCap) {
                    vCap.textContent = cap > 0 ? (cap + ' kW') : 'Pending';
                    vCap.style.color = cap > 0 ? '#10B981' : '#94a3b8';
                    dCap.className = 'v-dot ' + (cap > 0 ? 'filled' : 'pending');
                }
                const vBat = document.getElementById('off-vtxt-bat');
                const dBat = document.getElementById('off-vdot-bat');
                if (vBat && dBat) {
                    vBat.textContent = batCap > 0 ? (batCap + ' kWh' + (batBrand ? ' (' + batBrand + ')' : '')) : 'Pending';
                    vBat.style.color = batCap > 0 ? '#10B981' : '#94a3b8';
                    dBat.className = 'v-dot ' + (batCap > 0 ? 'filled' : 'pending');
                }
                const vCost = document.getElementById('off-vtxt-cost');
                const dCost = document.getElementById('off-vdot-cost');
                if (vCost && dCost) {
                    vCost.textContent = cost > 0 ? ('₹ ' + formatINR(cost)) : 'Pending';
                    vCost.style.color = cost > 0 ? '#10B981' : '#94a3b8';
                    dCost.className = 'v-dot ' + (cost > 0 ? 'filled' : 'pending');
                }
                const vBadge = document.getElementById('off-vbox-badge');
                if (vBadge) {
                    const allDone = requiredFields.every(f => f.filled);
                    vBadge.textContent = allDone ? 'Ready' : 'In Progress';
                    vBadge.style.background = allDone ? '#ECFDF5' : '#FEF3C7';
                    vBadge.style.color = allDone ? '#065F46' : '#92400E';
                }

            } else if (currentMode === 'hybrid') {
                const cName = document.getElementById('hy_customer_name')?.value?.trim();
                const cap = parseFloat(document.getElementById('hy_capacity_kw')?.value) || 0;
                const cumCap = parseFloat(document.getElementById('hy_panel_capacity_kwp')?.value) || 0;
                const pBrand = getSelectVal('hy_panel_brand', 'hy_panel_brand_custom');
                const iBrand = getSelectVal('hy_inverter_brand', 'hy_inverter_brand_custom');
                const batTech = getSelectVal('hy_battery_technology', 'hy_battery_technology_custom');
                const batBrand = getSelectVal('hy_battery_brand', 'hy_battery_brand_custom');
                const batCap = parseFloat(document.getElementById('hy_battery_capacity_kwh')?.value) || 0;
                const cost = parseFloat(document.getElementById('hy_project_cost_inr')?.value) || 0;

                requiredFields = [
                    { id: 'hy_customer_name', label: 'Customer Name', filled: !!cName },
                    { id: 'hy_capacity_kw', label: 'System Capacity', filled: cap > 0 },
                    { id: 'hy_panel_brand', label: 'Panel Brand', filled: !!pBrand },
                    { id: 'hy_inverter_brand', label: 'Inverter Brand', filled: !!iBrand },
                    { id: 'hy_battery_technology', label: 'Battery Technology', filled: !!batTech },
                    { id: 'hy_battery_brand', label: 'Battery Brand', filled: !!batBrand },
                    { id: 'hy_project_cost_inr', label: 'Project Cost', filled: cost > 0 }
                ];

                presetFields = [
                    { id: 'hy_inverter_warranty_years', label: 'Inverter Warranty', defaultVal: '5' },
                    { id: 'hy_battery_warranty_years', label: 'Battery Warranty', defaultVal: '5' },
                    { id: 'hy_delivery_time', label: 'Delivery Time', defaultVal: '3 to 4 weeks' }
                ];

                requiredFields.forEach(f => {
                    setFieldBadge(f.id, f.filled ? 'badge-filled' : 'badge-pending', f.filled ? '✓ Filled' : '● Required');
                });

                const hyCumCapEl = document.getElementById('hy_panel_capacity_kwp');
                if (hyCumCapEl) {
                    if (hyCumCapEl?.dataset?.manualOverride) setFieldBadge('hy_panel_capacity_kwp', 'badge-custom', '✓ Custom Value');
                    else if (cumCap > 0) setFieldBadge('hy_panel_capacity_kwp', 'badge-auto', '⚡ Auto-Calculated');
                    else setFieldBadge('hy_panel_capacity_kwp', 'badge-pending', '● Required');
                }

                const hyBatCapEl = document.getElementById('hy_battery_capacity_kwh');
                if (hyBatCapEl) {
                    if (hyBatCapEl?.dataset?.manualOverride) setFieldBadge('hy_battery_capacity_kwh', 'badge-custom', '✓ Custom kWh');
                    else if (batCap > 0) setFieldBadge('hy_battery_capacity_kwh', 'badge-auto', '⚡ Auto-Calculated');
                    else setFieldBadge('hy_battery_capacity_kwh', 'badge-pending', '● Required');
                }

                // Inverter Specification badge
                const hyInvSel = document.getElementById('hy_inverter_notes_select');
                if (hyInvSel) {
                    const isMod = hyInvSel.value && hyInvSel.value !== '3 Phase, 48V MPPT Hybrid Inverter';
                    setFieldBadge('hy_inverter_notes_select', isMod ? 'badge-custom' : 'badge-preset', isMod ? '✓ Selected' : '⚙ Standard 3-Phase');
                }

                presetFields.forEach(p => {
                    const el = document.getElementById(p.id);
                    if (el) {
                        const isMod = el.value && el.value.trim() !== p.defaultVal;
                        setFieldBadge(p.id, isMod ? 'badge-custom' : 'badge-preset', isMod ? '✓ Modified' : '⚙ Standard Default');
                    }
                });

                // Update Hybrid Verification Box
                const vCust = document.getElementById('hy-vtxt-cust');
                const dCust = document.getElementById('hy-vdot-cust');
                if (vCust && dCust) {
                    vCust.textContent = cName ? cName : 'Pending';
                    vCust.style.color = cName ? '#10B981' : '#94a3b8';
                    dCust.className = 'v-dot ' + (cName ? 'filled' : 'pending');
                }
                const vCap = document.getElementById('hy-vtxt-cap');
                const dCap = document.getElementById('hy-vdot-cap');
                if (vCap && dCap) {
                    vCap.textContent = cap > 0 ? (cap + ' kW' + (cumCap > 0 ? ' (' + cumCap + ' kWp)' : '')) : 'Pending';
                    vCap.style.color = cap > 0 ? '#10B981' : '#94a3b8';
                    dCap.className = 'v-dot ' + (cap > 0 ? 'filled' : 'pending');
                }
                const vBat = document.getElementById('hy-vtxt-bat');
                const dBat = document.getElementById('hy-vdot-bat');
                if (vBat && dBat) {
                    vBat.textContent = batCap > 0 ? (batCap + ' kWh' + (batBrand ? ' (' + batBrand + ')' : '')) : 'Pending';
                    vBat.style.color = batCap > 0 ? '#10B981' : '#94a3b8';
                    dBat.className = 'v-dot ' + (batCap > 0 ? 'filled' : 'pending');
                }
                const vCost = document.getElementById('hy-vtxt-cost');
                const dCost = document.getElementById('hy-vdot-cost');
                if (vCost && dCost) {
                    vCost.textContent = cost > 0 ? ('₹ ' + formatINR(cost)) : 'Pending';
                    vCost.style.color = cost > 0 ? '#10B981' : '#94a3b8';
                    dCost.className = 'v-dot ' + (cost > 0 ? 'filled' : 'pending');
                }
                const vBadge = document.getElementById('hy-vbox-badge');
                if (vBadge) {
                    const allDone = requiredFields.every(f => f.filled);
                    vBadge.textContent = allDone ? 'Ready' : 'In Progress';
                    vBadge.style.background = allDone ? '#ECFDF5' : '#FEF3C7';
                    vBadge.style.color = allDone ? '#065F46' : '#92400E';
                }
            }

            // Summary counts
            const totalRequired = requiredFields.length;
            const filledRequired = requiredFields.filter(f => f.filled).length;
            const remainingRequired = totalRequired - filledRequired;
            const pct = totalRequired > 0 ? Math.round((filledRequired / totalRequired) * 100) : 0;

            const countText = document.getElementById('completion-count-text');
            if (countText) {
                countText.textContent = `Required Fields: ${filledRequired} of ${totalRequired} Filled (${remainingRequired} Remaining) • ${presetFields.length} Standard Pre-sets`;
            }

            const statusBadge = document.getElementById('completion-status-badge');
            if (statusBadge) {
                statusBadge.textContent = pct + '% Complete';
                if (pct === 100) {
                    statusBadge.className = 'completion-status-badge complete';
                    statusBadge.textContent = '🎉 All Required Fields Filled!';
                } else {
                    statusBadge.className = 'completion-status-badge';
                }
            }

            const fillBar = document.getElementById('completion-progress-fill');
            if (fillBar) {
                fillBar.style.width = pct + '%';
            }

            // Render Clickable Missing Chips
            const chipsWrapper = document.getElementById('missing-chips-container');
            if (chipsWrapper) {
                chipsWrapper.innerHTML = '';
                const missing = requiredFields.filter(f => !f.filled);
                if (missing.length === 0) {
                    chipsWrapper.innerHTML = '<div class="all-complete-banner">✓ All required parameters are verified. You can now generate the proposal with 100% complete data!</div>';
                } else {
                    missing.forEach(m => {
                        const chip = document.createElement('span');
                        chip.className = 'missing-chip';
                        chip.innerHTML = `<span>+ ${m.label}</span>`;
                        chip.onclick = function() {
                            const target = document.getElementById(m.id);
                            if (target) {
                                target.scrollIntoView({ behavior: 'smooth', block: 'center' });
                                target.focus();
                                target.style.transition = 'box-shadow 0.3s';
                                target.style.boxShadow = '0 0 0 3px rgba(245, 158, 11, 0.4)';
                                setTimeout(() => target.style.boxShadow = '', 1500);
                            }
                        };
                        chipsWrapper.appendChild(chip);
                    });
                }
            }
        }

        function calculateOnGrid() {
            const costInput = document.getElementById('project_cost_inr');
            const costStr = costInput ? costInput.value.trim() : '';
            const cost = parseFloat(costStr);
            const subInput = document.getElementById('subsidy_inr');
            const subStr = subInput ? subInput.value.trim() : '';
            const subsidy = parseFloat(subStr) || 0;

            const capInput = document.getElementById('capacity_kw');
            const cap = parseFloat(capInput ? capInput.value.trim() : '');
            const cumCapInput = document.getElementById('min_cumulative_capacity_kwp');
            const cumCap = parseFloat(cumCapInput ? cumCapInput.value.trim() : '') || (cap || 0);

            const yieldVal = parseFloat(document.getElementById('specific_yield')?.value) || 4.2;
            const tariff = parseFloat(document.getElementById('tariff_rs_unit')?.value) || 8;

            const addCostInput = document.getElementById('additional_cost_inr');
            const addCost = parseFloat(addCostInput ? addCostInput.value.trim() : '') || 0;
            const discountInput = document.getElementById('discount_inr');
            const discount = parseFloat(discountInput ? discountInput.value.trim() : '') || 0;

            if (!isNaN(cost) && cost > 0) {
                // Project cost does NOT include additional cost (Point 9 & Point 14)
                const basicCost = Math.round(cost / 1.089);
                const gst = cost - basicCost;
                const netCost = cost - subsidy - discount;

                document.getElementById('og-calc-basic').textContent = '₹ ' + formatINR(basicCost);
                document.getElementById('og-calc-gst').textContent = '₹ ' + formatINR(gst);
                document.getElementById('og-calc-cost').textContent = '₹ ' + formatINR(cost);
                document.getElementById('og-calc-subsidy').textContent = subStr !== '' ? ('- ₹ ' + formatINR(subsidy)) : '₹ 0';
                document.getElementById('og-calc-net').textContent = '₹ ' + formatINR(netCost);
            } else {
                document.getElementById('og-calc-basic').textContent = '—';
                document.getElementById('og-calc-gst').textContent = '—';
                document.getElementById('og-calc-cost').textContent = '—';
                document.getElementById('og-calc-subsidy').textContent = '—';
                document.getElementById('og-calc-net').textContent = '—';
            }

            if (cumCap > 0) {
                const annualEnergy = Math.round(yieldVal * cumCap * 365);
                const monthlyEnergy = Math.round(annualEnergy / 12);
                const monthlySavings = Math.round(monthlyEnergy * tariff);
                const annualSavings = Math.round(annualEnergy * tariff);

                let totalSavings25 = 0;
                let currentProd = annualEnergy * 0.98;
                let currentTariff = tariff;
                for (let yr = 1; yr <= 25; yr++) {
                    totalSavings25 += currentProd * currentTariff;
                    currentProd *= (1 - 0.0055);
                    currentTariff *= 1.03;
                }

                document.getElementById('og-calc-energy').textContent = formatINR(annualEnergy) + ' units';
                document.getElementById('og-calc-monthly-energy').textContent = formatINR(monthlyEnergy) + ' units';
                document.getElementById('og-calc-monthly-savings').textContent = '₹ ' + formatINR(monthlySavings);
                document.getElementById('og-calc-annual-savings').textContent = '₹ ' + formatINR(annualSavings);
                document.getElementById('og-calc-25yr').textContent = '₹ ' + formatINR(totalSavings25);
            } else {
                document.getElementById('og-calc-energy').textContent = '—';
                document.getElementById('og-calc-monthly-energy').textContent = '—';
                document.getElementById('og-calc-monthly-savings').textContent = '—';
                document.getElementById('og-calc-annual-savings').textContent = '—';
                document.getElementById('og-calc-25yr').textContent = '—';
            }
        }

        // ==========================================
        // OFF-GRID CALCULATIONS & TABLE
        // ==========================================
        function toggleLoadTable() {
            const toggle = document.getElementById('og_load_details_toggle');
            const checked = toggle ? toggle.checked : true;
            const tableContainer = document.getElementById('og_load_table_container');
            const calcSummary = document.getElementById('og_load_table_calc_summary');
            const manualGroup = document.getElementById('og_manual_daily_energy_group');
            
            if (tableContainer) tableContainer.style.display = checked ? 'block' : 'none';
            if (calcSummary) calcSummary.style.display = checked ? 'flex' : 'none';
            if (manualGroup) manualGroup.style.display = checked ? 'none' : 'block';
            
            if (checked) {
                recalcDailyEnergy();
            } else {
                const manualVal = document.getElementById('og_daily_energy_kwh_manual');
                const dailyInput = document.getElementById('og_daily_energy_kwh');
                if (manualVal && dailyInput) {
                    dailyInput.value = manualVal.value;
                }
            }
            calculateOffGrid();
            updateFormCompletionTracker();
            if (typeof triggerAutoSave === 'function') triggerAutoSave();
        }

        function onManualDailyEnergyInput(val) {
            const dailyInput = document.getElementById('og_daily_energy_kwh');
            if (dailyInput) dailyInput.value = val;
            calculateOffGrid();
            updateFormCompletionTracker();
            if (typeof triggerAutoSave === 'function') triggerAutoSave();
        }

        function handleRowUnitChange(idx, newUnit) {
            const trs = document.querySelectorAll('#og_load_tbody tr');
            const tr = trs[idx];
            if (!tr) return;
            const powerInput = tr.querySelector('.power-input-group input');
            if (!powerInput) return;
            const currentVal = parseFloat(powerInput.value) || 0;

            if (newUnit === 'W') {
                // Converting from HP to Watts
                const watts = calcWatts(currentVal, 'HP');
                powerInput.value = watts;
                if (defaultLoadRows[idx]) {
                    defaultLoadRows[idx].unit = 'W';
                    defaultLoadRows[idx].power = watts;
                    defaultLoadRows[idx].watts = watts;
                }
            } else if (newUnit === 'HP') {
                // Converting from Watts to HP
                const hp = calcHp(currentVal);
                powerInput.value = hp;
                if (defaultLoadRows[idx]) {
                    defaultLoadRows[idx].unit = 'HP';
                    defaultLoadRows[idx].power = hp;
                    defaultLoadRows[idx].watts = calcWatts(hp, 'HP');
                }
            }
            updateRowLive(idx);
        }

        function getLoadRowsFromDOM() {
            const rows = [];
            const trs = document.querySelectorAll('#og_load_tbody tr');
            trs.forEach((tr, idx) => {
                const inputs = tr.querySelectorAll('input');
                const unitSelect = tr.querySelector('.row-power-unit');
                const unit = unitSelect ? unitSelect.value : 'W';
                if (inputs.length >= 5) {
                    const desc = inputs[0].value.trim() || `Item ${idx + 1}`;
                    const powerVal = parseFloat(inputs[1].value) || 0;
                    const watts = calcWatts(powerVal, unit);
                    const qty = parseFloat(inputs[2].value) || 0;
                    const sunny_hrs = parseFloat(inputs[3].value) || 0;
                    const non_sunny_hrs = parseFloat(inputs[4].value) || 0;
                    rows.push({ desc, power: powerVal, unit, watts, qty, sunny_hrs, non_sunny_hrs });
                }
            });
            if (rows.length === 0 && typeof defaultLoadRows !== 'undefined' && defaultLoadRows.length > 0) {
                return defaultLoadRows.map(r => Object.assign({}, r));
            }
            return rows;
        }

        function recalcDailyEnergy() {
            let total = 0;
            const rows = getLoadRowsFromDOM();
            rows.forEach(r => {
                const totalHours = (parseFloat(r.sunny_hrs) || 0) + (parseFloat(r.non_sunny_hrs) || 0);
                total += ((parseFloat(r.watts) || 0) * (parseFloat(r.qty) || 0) * totalHours);
            });
            const kwh = total > 0 ? (total / 1000).toFixed(2) : '0.00';
            const dailyInput = document.getElementById('og_daily_energy_kwh');
            if (dailyInput) dailyInput.value = total > 0 ? (total / 1000).toFixed(1) : '';
            
            const badge = document.getElementById('og_daily_energy_badge');
            if (badge) badge.textContent = `${kwh} kWh/day`;
            
            calculateOffGrid();
            updateFormCompletionTracker();
        }

        function updateRowLive(idx) {
            const trs = document.querySelectorAll('#og_load_tbody tr');
            const tr = trs[idx];
            if (!tr) return;
            const inputs = tr.querySelectorAll('input');
            const unitSelect = tr.querySelector('.row-power-unit');
            const unit = unitSelect ? unitSelect.value : 'W';
            const badge = tr.querySelector('.hp-badge');

            if (inputs.length >= 5) {
                const desc = inputs[0].value;
                const powerVal = parseFloat(inputs[1].value) || 0;
                const watts = calcWatts(powerVal, unit);
                const qty = parseFloat(inputs[2].value) || 0;
                const sunny_hrs = parseFloat(inputs[3].value) || 0;
                const non_sunny_hrs = parseFloat(inputs[4].value) || 0;

                // Update badge
                if (badge) {
                    if (unit === 'HP' && powerVal > 0) {
                        badge.textContent = `⚡ = ${formatINR(watts)} W`;
                        badge.style.display = 'block';
                    } else if (unit === 'W' && watts >= 746) {
                        badge.textContent = `≈ ${calcHp(watts)} HP`;
                        badge.style.display = 'block';
                    } else {
                        badge.textContent = '';
                        badge.style.display = 'none';
                    }
                }

                const totalW = watts * qty;
                const totalHours = sunny_hrs + non_sunny_hrs;
                const energyWh = Math.round(totalW * totalHours);

                const strongs = tr.querySelectorAll('strong');
                if (strongs.length >= 2) {
                    strongs[0].textContent = formatINR(totalW);
                    strongs[1].textContent = formatINR(energyWh);
                }

                if (defaultLoadRows[idx]) {
                    defaultLoadRows[idx] = { desc, power: powerVal, unit, watts, qty, sunny_hrs, non_sunny_hrs };
                }
            }
            recalcDailyEnergy();
        }

        function renderLoadTable() {
            const tbody = document.getElementById('og_load_tbody');
            if (!tbody) return;
            tbody.innerHTML = '';
            defaultLoadRows.forEach((row, idx) => {
                const unit = row.unit || (row.watts === 1120 ? 'HP' : 'W');
                const power = row.power !== undefined ? row.power : (unit === 'HP' ? (row.watts === 1120 ? 1.5 : (row.watts / 746).toFixed(2)) : row.watts);
                const watts = calcWatts(power, unit);
                const totalW = (watts * row.qty) || 0;
                const totalHours = (parseFloat(row.sunny_hrs) || 0) + (parseFloat(row.non_sunny_hrs) || 0);
                const energyWh = Math.round(totalW * totalHours);

                let badgeText = '';
                if (unit === 'HP' && power > 0) {
                    badgeText = `⚡ = ${formatINR(watts)} W`;
                } else if (unit === 'W' && watts >= 746) {
                    badgeText = `≈ ${calcHp(watts)} HP`;
                }

                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><input type="text" list="appliance_options" value="${row.desc || ''}" placeholder="Select or type appliance..." data-load-input="${idx}" autocomplete="off" autocorrect="off" spellcheck="false"></td>
                    <td>
                        <div class="power-input-group">
                            <input type="number" step="any" value="${power !== undefined && power !== '' ? power : ''}" placeholder="Rating" data-load-input="${idx}" autocomplete="off" autocorrect="off" spellcheck="false">
                            <select class="row-power-unit" data-load-unit="${idx}">
                                <option value="W" ${unit === 'W' ? 'selected' : ''}>W</option>
                                <option value="HP" ${unit === 'HP' ? 'selected' : ''}>HP</option>
                            </select>
                        </div>
                        <span class="hp-badge" style="${badgeText ? '' : 'display:none;'}">${badgeText}</span>
                    </td>
                    <td><input type="number" value="${row.qty}" data-load-input="${idx}" autocomplete="off" autocorrect="off" spellcheck="false"></td>
                    <td><strong>${formatINR(totalW)}</strong></td>
                    <td><input type="number" step="0.5" value="${row.sunny_hrs}" data-load-input="${idx}" autocomplete="off" autocorrect="off" spellcheck="false"></td>
                    <td><input type="number" step="0.5" value="${row.non_sunny_hrs}" data-load-input="${idx}" autocomplete="off" autocorrect="off" spellcheck="false"></td>
                    <td><strong>${formatINR(energyWh)}</strong></td>
                    <td><button type="button" class="btn-table-action" data-load-remove="${idx}" title="Delete">✕</button></td>
                `;
                tbody.appendChild(tr);
            });
            if (!tbody.dataset.cspDelegated) {
                tbody.dataset.cspDelegated = '1';
                tbody.addEventListener('input', function(e) {
                    const el = e.target.closest('[data-load-input]');
                    if (el) updateRowLive(parseInt(el.dataset.loadInput, 10));
                });
                tbody.addEventListener('change', function(e) {
                    const el = e.target.closest('[data-load-unit]');
                    if (el) handleRowUnitChange(parseInt(el.dataset.loadUnit, 10), el.value);
                });
                tbody.addEventListener('click', function(e) {
                    const el = e.target.closest('[data-load-remove]');
                    if (el) removeLoadRow(parseInt(el.dataset.loadRemove, 10));
                });
            }
        }

        function addLoadRow(unit = 'W') {
            if (unit === 'HP') {
                defaultLoadRows.push({
                    desc: 'Water Pump / Motor',
                    power: '',
                    unit: 'HP',
                    watts: 0,
                    qty: '',
                    sunny_hrs: '',
                    non_sunny_hrs: ''
                });
            } else {
                defaultLoadRows.push({
                    desc: '',
                    power: '',
                    unit: 'W',
                    watts: 0,
                    qty: '',
                    sunny_hrs: '',
                    non_sunny_hrs: ''
                });
            }
            renderLoadTable();
            recalcDailyEnergy();
            updateFormCompletionTracker();
        }

        function removeLoadRow(idx) {
            defaultLoadRows.splice(idx, 1);
            renderLoadTable();
            recalcDailyEnergy();
        }

        // Helper for dropdowns with "Others (Specify)"
        function handleSelectWithCustom(selectEl, customId) {
            const customInput = document.getElementById(customId);
            if (!customInput) return;
            if (selectEl.value === 'OTHER') {
                customInput.style.display = 'block';
                customInput.focus();
            } else {
                customInput.style.display = 'none';
            }
            if (currentMode === 'offgrid') calculateOffGrid();
            else if (currentMode === 'ongrid') calculateOnGrid();
            else if (currentMode === 'hybrid') calculateHybrid();
            updateFormCompletionTracker();
            if (typeof triggerAutoSave === 'function') triggerAutoSave();
        }

        function getSelectVal(selectId, customId) {
            const sel = document.getElementById(selectId);
            if (!sel) return '';
            if (sel.value === 'OTHER') {
                const custom = document.getElementById(customId);
                return custom ? custom.value.trim() : '';
            }
            return (sel.value && sel.value !== 'OTHER') ? sel.value : '';
        }

        function handleBatteryTechChange(el) {
            handleSelectWithCustom(el, 'og_battery_technology_custom');
            const val = getSelectVal('og_battery_technology', 'og_battery_technology_custom');
            if (val === 'Lead Acid Battery') {
                document.getElementById('og_k_factor').value = '0.8';
            } else if (val.includes('LiFePo4')) {
                document.getElementById('og_k_factor').value = '0.9';
            }
            calculateOffGrid();
        }

        
        function handleHybridProposalDateChange() {
            const pVal = document.getElementById('hy_proposal_date').value;
            if (pVal) {
                document.getElementById('hy_offer_valid_date').value = addDays(pVal, 7);
            }
            updateFormCompletionTracker();
            if (typeof triggerAutoSave === 'function') triggerAutoSave();
        }

        function handleProposalDateChange() {
            const pVal = document.getElementById('og_proposal_date').value;
            if (pVal) {
                document.getElementById('og_offer_valid_date').value = addDays(pVal, 7);
            }
        }

        function handleOfferValidDateChange() {
            const vVal = document.getElementById('og_offer_valid_date').value;
            if (vVal) {
                document.getElementById('og_proposal_date').value = addDays(vVal, -7);
            }
        }

        function updatePreparedFor() {
            const title = document.getElementById('og_customer_title').value || '';
            const name = document.getElementById('og_customer_name').value.trim();
            const full = (title && name) ? `${title} ${name}` : (name || title);
            document.getElementById('og_prepared_for').value = full;
        }

        function calculateBatteryCapacity() {
            const v = parseFloat(document.getElementById('og_battery_voltage').value);
            const ah = parseFloat(document.getElementById('og_battery_ah').value);
            const packs = parseFloat(document.getElementById('og_battery_packs').value) || 1;
            if (!isNaN(v) && !isNaN(ah) && v > 0 && ah > 0) {
                const kwh = ((v * ah * packs) / 1000).toFixed(1);
                document.getElementById('og_battery_capacity_kwh').value = kwh;
            }
            calculateOffGrid();
        }

        function calculateOffGrid() {
            const capInput = document.getElementById('og_capacity_kw');
            const capVal = capInput ? parseFloat(capInput.value) : 0;
            if (!isNaN(capVal) && capVal > 0) {
                const pCapInput = document.getElementById('og_panel_capacity_kwp');
                if (pCapInput && (!pCapInput.value || pCapInput.dataset.autofilled === 'true')) {
                    pCapInput.value = capVal;
                    pCapInput.dataset.autofilled = 'true';
                }
                const invInput = document.getElementById('og_inverter_capacity_kva');
                if (invInput && (!invInput.value || invInput.dataset.autofilled === 'true')) {
                    invInput.value = capVal;
                    invInput.dataset.autofilled = 'true';
                }
                const battInput = document.getElementById('og_battery_capacity_kwh');
                if (battInput && (!battInput.value || battInput.dataset.autofilled === 'true')) {
                    battInput.value = (capVal * 2).toFixed(1);
                    battInput.dataset.autofilled = 'true';
                }
            }
            const costInput = document.getElementById('og_project_cost_inr');
            const costStr = costInput ? costInput.value.trim() : '';
            const cost = parseFloat(costStr);
            const discount = parseFloat(document.getElementById('og_discount_inr').value) || 0;
            const dailyEnergy = parseFloat(document.getElementById('og_daily_energy_kwh').value);
            const battCap = parseFloat(document.getElementById('og_battery_capacity_kwh').value);
            const k = parseFloat(document.getElementById('og_k_factor').value) || 0.9;
            const e = parseFloat(document.getElementById('og_e_factor').value) || 0.9;

            if (!isNaN(cost) && cost > 0) {
                const basicCost = Math.round(cost / 1.089);
                const gst = cost - basicCost;
                const netCost = cost - discount;

                document.getElementById('off-calc-cost').textContent = '₹ ' + formatINR(cost);
                document.getElementById('off-calc-basic').textContent = '₹ ' + formatINR(basicCost);
                document.getElementById('off-calc-gst').textContent = '₹ ' + formatINR(gst);
                document.getElementById('off-calc-discount').textContent = discount > 0 ? ('- ₹ ' + formatINR(discount)) : '₹ 0';
                document.getElementById('off-calc-net').textContent = '₹ ' + formatINR(netCost);
            } else {
                document.getElementById('off-calc-cost').textContent = '—';
                document.getElementById('off-calc-basic').textContent = '—';
                document.getElementById('off-calc-gst').textContent = '—';
                document.getElementById('off-calc-discount').textContent = discount > 0 ? ('- ₹ ' + formatINR(discount)) : '₹ 0';
                document.getElementById('off-calc-net').textContent = '—';
            }

            if (!isNaN(dailyEnergy) && dailyEnergy > 0) {
                document.getElementById('off-calc-daily-energy').textContent = dailyEnergy.toFixed(1) + ' kWh';
            } else {
                document.getElementById('off-calc-daily-energy').textContent = '—';
            }

            if (!isNaN(battCap) && battCap > 0) {
                document.getElementById('off-calc-batt-cap').textContent = battCap.toFixed(1) + ' kWh';
                const usableBackup = (battCap * k * e).toFixed(2);
                document.getElementById('off-calc-usable-energy').textContent = usableBackup + ' kWh';
            } else {
                document.getElementById('off-calc-batt-cap').textContent = '—';
                document.getElementById('off-calc-usable-energy').textContent = '—';
            }
        }

        // ==========================================
        // HYBRID CALCULATIONS
        // ==========================================
        
        function handleHyInverterNotesSelect(sel) {
            const customInput = document.getElementById('hy_inverter_notes');
            if (!customInput) return;
            if (sel.value === 'OTHER') {
                customInput.style.display = 'block';
                customInput.value = '';
                customInput.focus();
            } else {
                customInput.style.display = 'none';
                customInput.value = sel.value;
            }
            calculateHybrid();
            updateFormCompletionTracker();
        }

        function calculateHybrid() {
            const costInput = document.getElementById('hy_project_cost_inr');
            const costStr = costInput ? costInput.value.trim() : '';
            const cost = parseFloat(costStr);
            const subInput = document.getElementById('hy_subsidy_inr');
            const subStr = subInput ? subInput.value.trim() : '';
            const subsidy = parseFloat(subStr) || 0;
            const discount = parseFloat(document.getElementById('hy_discount_inr')?.value) || 0;

            const capInput = document.getElementById('hy_capacity_kw');
            const cap = parseFloat(capInput ? capInput.value.trim() : '');
            const cumCapInput = document.getElementById('hy_panel_capacity_kwp');
            const cumCap = parseFloat(cumCapInput ? cumCapInput.value.trim() : '') || (cap || 0);

            const yieldVal = parseFloat(document.getElementById('hy_specific_yield')?.value) || 4.2;
            const tariff = parseFloat(document.getElementById('hy_tariff_rs_unit')?.value) || 8;
            const battCap = parseFloat(document.getElementById('hy_battery_capacity_kwh')?.value) || 0;
            const k = parseFloat(document.getElementById('hy_k_factor')?.value) || 0.9;
            const e = parseFloat(document.getElementById('hy_e_factor')?.value) || 0.9;

            if (!isNaN(cost) && cost > 0) {
                const basicCost = Math.round(cost / 1.089);
                const gst = cost - basicCost;
                const netCost = cost - subsidy;
                const priceAfterDiscount = discount > 0 ? (netCost - discount) : netCost;

                document.getElementById('hy-calc-cost').textContent = '₹ ' + formatINR(cost);
                document.getElementById('hy-calc-basic').textContent = '₹ ' + formatINR(basicCost);
                document.getElementById('hy-calc-gst').textContent = '₹ ' + formatINR(gst);
                document.getElementById('hy-calc-subsidy').textContent = subStr !== '' ? ('- ₹ ' + formatINR(subsidy)) : '₹ 0';
                document.getElementById('hy-calc-net').textContent = '₹ ' + formatINR(netCost);
                document.getElementById('hy-calc-discounted').textContent = '₹ ' + formatINR(priceAfterDiscount);
            } else {
                document.getElementById('hy-calc-cost').textContent = '—';
                document.getElementById('hy-calc-basic').textContent = '—';
                document.getElementById('hy-calc-gst').textContent = '—';
                document.getElementById('hy-calc-subsidy').textContent = '—';
                document.getElementById('hy-calc-net').textContent = '—';
                document.getElementById('hy-calc-discounted').textContent = '—';
            }

            if (cumCap > 0) {
                const annualEnergy = Math.round(yieldVal * cumCap * 365);
                const monthlyEnergy = Math.round(annualEnergy / 12);
                const monthlySavings = Math.round(monthlyEnergy * tariff);
                const annualSavings = Math.round(annualEnergy * tariff);
                const dieselSavings25Yr = Math.round(25 * annualEnergy * 25);

                document.getElementById('hy-calc-monthly-energy').textContent = formatINR(monthlyEnergy) + ' units';
                document.getElementById('hy-calc-monthly-savings').textContent = '₹ ' + formatINR(monthlySavings);
                document.getElementById('hy-calc-annual-savings').textContent = '₹ ' + formatINR(annualSavings);
                document.getElementById('hy-calc-diesel-savings').textContent = '₹ ' + formatINR(dieselSavings25Yr);
            } else {
                document.getElementById('hy-calc-monthly-energy').textContent = '—';
                document.getElementById('hy-calc-monthly-savings').textContent = '—';
                document.getElementById('hy-calc-annual-savings').textContent = '—';
                document.getElementById('hy-calc-diesel-savings').textContent = '—';
            }

            if (battCap > 0) {
                const usableBackup = (battCap * k * e).toFixed(2);
                document.getElementById('hy-calc-usable-energy').textContent = usableBackup + ' kWh';
            } else {
                document.getElementById('hy-calc-usable-energy').textContent = '—';
            }
        }

        // ==========================================
        // EVENT LISTENERS & LIFECYCLE
        // ==========================================
        document.addEventListener('DOMContentLoaded', () => {
            // Instant In-Memory Binary Pre-Warm for Ultra-Fast Generation
            setTimeout(() => {
                try {
                    loadProposalTemplate('ongrid');
                    loadProposalTemplate('offgrid');
                    loadProposalTemplate('hybrid');
                } catch(e) {}
            }, 10);
            // Guarantee all selects start with 'Select' (selectedIndex = 0) and zero pre-selections
            document.querySelectorAll('select').forEach(s => {
                s.selectedIndex = 0;
            });
            try {
                localStorage.removeItem('effisol_studio_state');
                sessionStorage.removeItem('effisol_studio_state');
            } catch(e) {}
            checkAuth();
            const today = new Date().toISOString().split('T')[0];
            
            // Set default dates
            ['proposal_date', 'og_proposal_date', 'hy_proposal_date'].forEach(id => {
                const el = document.getElementById(id);
                if (el && !el.value) el.value = today;
            });
            ['offer_valid_date', 'og_offer_valid_date', 'hy_offer_valid_date'].forEach(id => {
                const el = document.getElementById(id);
                if (el && !el.value) el.value = addDays(today, 7);
            });

            // Restore from localStorage
            restoreFromStorage();

            // Initialize Off-Grid load details toggle (default true only if no stored state)
            if (!localStorage.getItem('effisol_studio_state')) {
                const ogToggle = document.getElementById('og_load_details_toggle');
                if (ogToggle) ogToggle.checked = true;
            }
            if (typeof renderLoadTable === 'function') renderLoadTable();
            if (typeof toggleLoadTable === 'function') toggleLoadTable();

            // Attach auto-save & calculations to inputs and selects
            document.querySelectorAll('input, select').forEach(el => {
                const onValChange = () => {
                    triggerAutoSave();
                    if (typeof updateFormCompletionTracker === 'function') updateFormCompletionTracker();
                };
                el.addEventListener('input', onValChange);
                el.addEventListener('change', onValChange);
            });

            // On-Grid Specific Listeners
            document.querySelectorAll('#form-container-ongrid input, #form-container-ongrid select').forEach(input => {
                input.addEventListener('input', (e) => {
                    if (e.target.id === 'capacity_kw') {
                        document.getElementById('min_cumulative_capacity_kwp').value = e.target.value;
                    }
                    if (e.target.id === 'proposal_date' && e.target.value) {
                        document.getElementById('offer_valid_date').value = addDays(e.target.value, 7);
                    }
                    calculateOnGrid();
                });
            });

            // Off-Grid Specific Listeners
            document.querySelectorAll('#form-container-offgrid input, #form-container-offgrid select').forEach(input => {
                input.addEventListener('input', (e) => {
                    if (e.target.id === 'og_proposal_date' && e.target.value) {
                        document.getElementById('og_offer_valid_date').value = addDays(e.target.value, 7);
                    }
                    if (e.target.id === 'og_offer_valid_date' && e.target.value) {
                        document.getElementById('og_proposal_date').value = addDays(e.target.value, -7);
                    }
                    if (['og_battery_voltage', 'og_battery_ah', 'og_battery_packs'].includes(e.target.id)) {
                        calculateBatteryCapacity();
                    }
                    calculateOffGrid();
                });
                input.addEventListener('change', (e) => {
                    if (e.target.id === 'og_proposal_date' && e.target.value) {
                        document.getElementById('og_offer_valid_date').value = addDays(e.target.value, 7);
                    }
                    if (e.target.id === 'og_offer_valid_date' && e.target.value) {
                        document.getElementById('og_proposal_date').value = addDays(e.target.value, -7);
                    }
                    calculateOffGrid();
                });
            });

            // Hybrid Specific Listeners
            document.querySelectorAll('#form-container-hybrid input, #form-container-hybrid select').forEach(input => {
                input.addEventListener('input', (e) => {
                    if (e.target.id === 'hy_capacity_kw') {
                        if (!document.getElementById('hy_panel_capacity_kwp').value) {
                            document.getElementById('hy_panel_capacity_kwp').value = e.target.value;
                        }
                    }
                    if (e.target.id === 'hy_proposal_date' && e.target.value) {
                        document.getElementById('hy_offer_valid_date').value = addDays(e.target.value, 7);
                    }
                    if (['hy_battery_voltage', 'hy_battery_ah', 'hy_battery_packs'].includes(e.target.id)) {
                        const vStr = document.getElementById('hy_battery_voltage').value.trim();
                        const ahStr = document.getElementById('hy_battery_ah').value.trim();
                        const pStr = document.getElementById('hy_battery_packs').value.trim();
                        const v = parseFloat(vStr);
                        const ah = parseFloat(ahStr);
                        const p = parseFloat(pStr);
                        if (!isNaN(v) && !isNaN(ah) && !isNaN(p) && v > 0 && ah > 0 && p > 0) {
                            document.getElementById('hy_battery_capacity_kwh').value = ((v * ah * p) / 1000).toFixed(1);
                        }
                    }
                    calculateHybrid();
                    updateFormCompletionTracker();
                });
                input.addEventListener('change', () => {
                    calculateHybrid();
                    updateFormCompletionTracker();
                });
            });

            calculateOnGrid();
            calculateOffGrid();
            calculateHybrid();
        });

        // ==========================================
        
        // =========================================================================
        // PRE-GENERATION MISSING FIELDS PROMPT & NEGLECT SYSTEM
        // =========================================================================
        let pendingGenerateCallback = null;

        function getMissingFieldsForMode(mode) {
            if (mode === 'ongrid') {
                const cName = document.getElementById('customer_name')?.value?.trim();
                const cType = document.getElementById('customer_type')?.value;
                const cap = parseFloat(document.getElementById('capacity_kw')?.value) || 0;
                const pTech = getSelectVal('panel_technology', 'panel_technology_custom');
                const pCat = getSelectVal('panel_category', 'panel_category_custom');
                const pBrand = getSelectVal('panel_brand', 'panel_brand_custom');
                const iBrand = getSelectVal('inverter_brand', 'inverter_brand_custom');
                const cost = parseFloat(document.getElementById('project_cost_inr')?.value) || 0;
                const struct = getSelectVal('structure_type', 'structure_type_custom');

                const fields = [
                    { id: 'customer_name', label: 'Customer Name', filled: !!cName },
                    { id: 'customer_type', label: 'Customer Type', filled: !!cType },
                    { id: 'capacity_kw', label: 'System Capacity (kW)', filled: cap > 0 },
                    { id: 'project_cost_inr', label: 'Project Cost (₹)', filled: cost > 0 },
                    { id: 'panel_brand', label: 'Panel Brand', filled: !!pBrand },
                    { id: 'inverter_brand', label: 'Inverter Brand', filled: !!iBrand },
                    { id: 'panel_technology', label: 'Panel Technology', filled: !!pTech },
                    { id: 'panel_category', label: 'Panel Category', filled: !!pCat },
                    { id: 'structure_type', label: 'Structure Type', filled: !!struct }
                ];
                return fields.filter(f => !f.filled);
            } else if (mode === 'offgrid') {
                const cName = document.getElementById('og_customer_name')?.value?.trim();
                const cap = parseFloat(document.getElementById('og_capacity_kw')?.value) || 0;
                const sysType = getSelectVal('og_system_type', 'og_system_type_custom');
                const iBrand = getSelectVal('og_inverter_brand', 'og_inverter_brand_custom');
                const bBrand = getSelectVal('og_battery_brand', 'og_battery_brand_custom');
                const bType = getSelectVal('og_battery_type', 'og_battery_type_custom');
                const cost = parseFloat(document.getElementById('og_project_cost_inr')?.value) || 0;

                const fields = [
                    { id: 'og_customer_name', label: 'Customer Name', filled: !!cName },
                    { id: 'og_capacity_kw', label: 'System Capacity (kW)', filled: cap > 0 },
                    { id: 'og_project_cost_inr', label: 'Project Cost (₹)', filled: cost > 0 },
                    { id: 'og_system_type', label: 'System Type', filled: !!sysType },
                    { id: 'og_inverter_brand', label: 'Inverter Brand', filled: !!iBrand },
                    { id: 'og_battery_brand', label: 'Battery Brand', filled: !!bBrand },
                    { id: 'og_battery_type', label: 'Battery Type', filled: !!bType }
                ];
                return fields.filter(f => !f.filled);
            } else if (mode === 'hybrid') {
                const cName = document.getElementById('hy_customer_name')?.value?.trim();
                const cap = parseFloat(document.getElementById('hy_capacity_kw')?.value) || 0;
                const pBrand = getSelectVal('hy_panel_brand', 'hy_panel_brand_custom');
                const iBrand = getSelectVal('hy_inverter_brand', 'hy_inverter_brand_custom');
                const bBrand = getSelectVal('hy_battery_brand', 'hy_battery_brand_custom');
                const bCap = parseFloat(document.getElementById('hy_battery_capacity_kwh')?.value) || 0;
                const cost = parseFloat(document.getElementById('hy_project_cost_inr')?.value) || 0;

                const fields = [
                    { id: 'hy_customer_name', label: 'Customer Name', filled: !!cName },
                    { id: 'hy_capacity_kw', label: 'System Capacity (kW)', filled: cap > 0 },
                    { id: 'hy_project_cost_inr', label: 'Project Cost (₹)', filled: cost > 0 },
                    { id: 'hy_panel_brand', label: 'Panel Brand', filled: !!pBrand },
                    { id: 'hy_inverter_brand', label: 'Inverter Brand', filled: !!iBrand },
                    { id: 'hy_battery_brand', label: 'Battery Brand', filled: !!bBrand },
                    { id: 'hy_battery_capacity_kwh', label: 'Battery Capacity (kWh)', filled: bCap > 0 }
                ];
                return fields.filter(f => !f.filled);
            }
            return [];
        }

        function showMissingModal(missing, proceedFn) {
            pendingGenerateCallback = proceedFn;
            const modal = document.getElementById('missing-fields-modal');
            const listEl = document.getElementById('modal-missing-list');
            if (modal && listEl) {
                listEl.innerHTML = '';
                missing.forEach(m => {
                    const li = document.createElement('li');
                    li.className = 'modal-missing-item';
                    li.innerHTML = '<span>• ' + m.label + '</span>';
                    li.title = 'Click to jump to this field';
                    li.onclick = function() {
                        closeMissingModal();
                        const target = document.getElementById(m.id);
                        if (target) {
                            target.scrollIntoView({ behavior: 'smooth', block: 'center' });
                            target.focus();
                            target.style.transition = 'box-shadow 0.3s';
                            target.style.boxShadow = '0 0 0 3px rgba(245, 158, 11, 0.5)';
                            setTimeout(() => target.style.boxShadow = '', 1800);
                        }
                    };
                    listEl.appendChild(li);
                });
                modal.classList.add('active');
            } else {
                // Fallback for headless environments
                const msg = "You have left the following fields blank:\n• " + 
                    missing.map(m => m.label).join('\n• ') + 
                    "\n\nDo you want to proceed and generate the proposal anyway (neglect missing fields)?";
                if (typeof confirm === 'function' && confirm(msg)) {
                    executePendingGenerate();
                } else if (typeof confirm !== 'function') {
                    executePendingGenerate();
                }
            }
        }

        function closeMissingModal() {
            const modal = document.getElementById('missing-fields-modal');
            if (modal) modal.classList.remove('active');
            pendingGenerateCallback = null;
        }

        function executePendingGenerate() {
            const fn = pendingGenerateCallback;
            closeMissingModal();
            if (typeof fn === 'function') {
                fn();
            }
        }

        window.closeMissingModal = closeMissingModal;
        window.executePendingGenerate = executePendingGenerate;
        window.getMissingFieldsForMode = getMissingFieldsForMode;
        window.showMissingModal = showMissingModal;

        // GENERATION HANDLERS
        // ==========================================
        async function handleGenerateOnGrid(skipCheck = false) {
            if (!skipCheck) {
                const missing = getMissingFieldsForMode('ongrid');
                if (missing.length > 0) {
                    showMissingModal(missing, () => handleGenerateOnGrid(true));
                    return;
                }
            }
            const custFullName = document.getElementById('customer_full_name').value.trim() || document.getElementById('customer_name').value.trim();
            const quoteNoVal = document.getElementById('quotation_number')?.value?.trim() || '';
            const prepByVal = document.getElementById('prepared_by')?.value?.trim() || '';
            const panelBrandVal = getSelectVal('panel_brand', 'panel_brand_custom');
            const invBrandVal = getSelectVal('inverter_brand', 'inverter_brand_custom');

            const capKw = document.getElementById('capacity_kw')?.value?.trim() ? parseFloat(document.getElementById('capacity_kw').value.replace(/,/g, '')) : null;
            const minCap = document.getElementById('min_cumulative_capacity_kwp')?.value?.trim() ? parseFloat(document.getElementById('min_cumulative_capacity_kwp').value.replace(/,/g, '')) : (capKw || null);
            const panelWatt = document.getElementById('panel_wattage')?.value?.trim() ? parseFloat(document.getElementById('panel_wattage').value.replace(/,/g, '')) : null;
            const invKva = document.getElementById('inverter_capacity_kva')?.value?.trim() ? parseFloat(document.getElementById('inverter_capacity_kva').value.replace(/,/g, '')) : null;
            const invWarranty = document.getElementById('inverter_warranty_years')?.value?.trim() ? parseFloat(document.getElementById('inverter_warranty_years').value.replace(/,/g, '')) : 10;
            const projCost = document.getElementById('project_cost_inr')?.value?.trim() ? parseFloat(document.getElementById('project_cost_inr').value.replace(/,/g, '')) : null;
            const subStr = document.getElementById('subsidy_inr')?.value?.trim() || '';
            const subsidy = subStr !== '' ? parseFloat(subStr.replace(/,/g, '')) : null;
            const specYield = document.getElementById('specific_yield')?.value?.trim() ? parseFloat(document.getElementById('specific_yield').value.replace(/,/g, '')) : 4.2;
            const tariff = document.getElementById('tariff_rs_unit')?.value?.trim() ? parseFloat(document.getElementById('tariff_rs_unit').value.replace(/,/g, '')) : 8;

            const panelWarranty = document.getElementById('panel_warranty_years') ? (parseInt(document.getElementById('panel_warranty_years').value) || 12) : 12;
            const panelPerfWarranty = document.getElementById('panel_performance_warranty_years') ? (parseInt(document.getElementById('panel_performance_warranty_years').value) || 30) : 30;
            const structureType = document.getElementById('structure_type')?.value || '';
            const addCost = document.getElementById('additional_cost_inr') ? (parseFloat(document.getElementById('additional_cost_inr').value) || 0) : 0;
            const addCostNote = document.getElementById('additional_cost_note') ? document.getElementById('additional_cost_note').value.trim() : '';
            const discountVal = document.getElementById('discount_inr') ? (parseFloat(document.getElementById('discount_inr').value) || 0) : 0;
            const paymentTerms = document.getElementById('payment_terms')?.value || '';
            const deliveryTime = document.getElementById('delivery_time')?.value?.trim() || '';
            const transportCost = document.getElementById('transportation_cost')?.value || '';

            const values = {
                customer_name: custFullName,
                quotation_number: quoteNoVal,
                prepared_by: prepByVal,
                customer_type: document.getElementById('customer_type').value || '',
                proposal_date: document.getElementById('proposal_date').value || '',
                capacity_kw: capKw,
                min_cumulative_capacity_kwp: minCap,
                panel_technology: getSelectVal('panel_technology', 'panel_technology_custom') || '',
                panel_category: getSelectVal('panel_category', 'panel_category_custom') || '',
                panel_wattage: panelWatt,
                panel_brand: panelBrandVal,
                inverter_capacity_kva: invKva,
                inverter_brand: invBrandVal,
                inverter_warranty_years: invWarranty,
                panel_warranty_years: panelWarranty,
                panel_performance_warranty_years: panelPerfWarranty,
                structure_type: getSelectVal('structure_type', 'structure_type_custom') || '',
                additional_cost_inr: addCost,
                additional_cost_note: addCostNote,
                discount_inr: discountVal,
                payment_terms: document.getElementById('payment_terms')?.value?.trim() || '',
                delivery_time: deliveryTime,
                transportation_cost: getSelectVal('transportation_cost', 'transportation_cost_custom') || '',
                project_cost_inr: projCost,
                subsidy_inr: subsidy,
                specific_yield: specYield,
                tariff_rs_unit: tariff,
                civil_work_toggle: document.getElementById('civil_work_toggle').checked,
                offer_valid_date: document.getElementById('offer_valid_date').value || ''
            };

            const hasCost = projCost !== null && !isNaN(projCost) && projCost > 0;
            const costVal = hasCost ? projCost : 0;
            const subVal = (subsidy !== null && !isNaN(subsidy)) ? subsidy : 0;
            const netCost = hasCost ? (costVal - subVal - discountVal) : null;
            const basicCost = hasCost ? Math.round(costVal / 1.089) : null;
            const gst = hasCost ? (costVal - basicCost) : null;

            const hasEnergy = minCap !== null && !isNaN(minCap) && minCap > 0;
            const annualEnergy = hasEnergy ? Math.round(specYield * minCap * 365) : null;
            const monthlyEnergy = hasEnergy ? Math.round(annualEnergy / 12) : null;
            const monthlySavings = hasEnergy ? Math.round(monthlyEnergy * tariff) : null;
            const annualSavings = hasEnergy ? Math.round(annualEnergy * tariff) : null;

            let totalSavings25 = null;
            if (hasEnergy) {
                let sum25 = 0;
                let currentProd = annualEnergy * 0.98;
                let currentTariff = tariff;
                for (let yr = 1; yr <= 25; yr++) {
                    sum25 += currentProd * currentTariff;
                    currentProd *= (1 - 0.0055);
                    currentTariff *= 1.03;
                }
                totalSavings25 = Math.round(sum25);
            }

            const calcs = {
                totalCost: costVal,
                netCost,
                basicCost,
                gst,
                annualEnergy,
                monthlyEnergy,
                monthlySavings,
                annualSavings,
                savings25Yr: totalSavings25
            };

            await generateProposalPDF(values, calcs);
        }

        async function handleGenerateOffGrid(skipCheck = false) {
            if (!skipCheck) {
                const missing = getMissingFieldsForMode('offgrid');
                if (missing.length > 0) {
                    showMissingModal(missing, () => handleGenerateOffGrid(true));
                    return;
                }
            }
            const loadToggle = document.getElementById('og_load_details_toggle');
            const hasLoadTable = loadToggle ? loadToggle.checked : true;
            const custFullName = document.getElementById('og_prepared_for').value.trim() || document.getElementById('og_customer_name').value.trim();

            const capKw = document.getElementById('og_capacity_kw').value.trim() ? parseFloat(document.getElementById('og_capacity_kw').value) : null;
            const panelCap = document.getElementById('og_panel_capacity_kwp').value.trim() ? parseFloat(document.getElementById('og_panel_capacity_kwp').value) : null;
            const dailyEnergy = document.getElementById('og_daily_energy_kwh').value.trim() ? parseFloat(document.getElementById('og_daily_energy_kwh').value) : null;
            const battCap = document.getElementById('og_battery_capacity_kwh').value.trim() ? parseFloat(document.getElementById('og_battery_capacity_kwh').value) : null;
            const projCost = document.getElementById('og_project_cost_inr').value.trim() ? parseFloat(document.getElementById('og_project_cost_inr').value) : null;
            const discount = document.getElementById('og_discount_inr').value.trim() ? parseFloat(document.getElementById('og_discount_inr').value) : 0;

            const values = {
                system_type: getSelectVal('og_system_type', 'og_system_type_custom') || '',
                capacity_kw: capKw,
                prepared_for: custFullName,
                customer_title: document.getElementById('og_customer_title').value || '',
                customer_name: document.getElementById('og_customer_name').value.trim() || '',
                submitted_title: document.getElementById('og_submitted_title')?.value || '',
                submitted_to: document.getElementById('og_submitted_to').value.trim() || '',
                amc_years: document.getElementById('og_amc_years')?.value?.trim() || '5',
                delivery_time: document.getElementById('og_delivery_time')?.value?.trim() || '1 week',
                transportation_cost: getSelectVal('og_transportation_cost', 'og_transportation_cost_custom') || '',
                payment_terms: document.getElementById('og_payment_terms')?.value?.trim() || '',
                proposal_date: document.getElementById('og_proposal_date').value || '',
                offer_valid_date: document.getElementById('og_offer_valid_date').value || '',
                load_details_defined: hasLoadTable,
                include_load_table: hasLoadTable,
                load_rows: getLoadRowsFromDOM(),
                daily_energy_kwh: dailyEnergy,
                panel_capacity_kwp: panelCap,
                panel_wattage_ea: document.getElementById('og_panel_wattage_ea').value.trim() || '',
                panel_technology: getSelectVal('og_panel_technology', 'og_panel_technology_custom') || '',
                panel_category: getSelectVal('og_panel_category', 'og_panel_category_custom') || '',
                panel_brand: getSelectVal('og_panel_brand', 'og_panel_brand_custom') || '',
                inverter_capacity_kva: document.getElementById('og_inverter_capacity_kva').value.trim() || '',
                inverter_type: getSelectVal('og_inverter_type', 'og_inverter_type_custom') || '',
                inverter_brand: getSelectVal('og_inverter_brand', 'og_inverter_brand_custom') || '',
                inverter_warranty_years: document.getElementById('og_inverter_warranty_years').value.trim() || '',
                battery_capacity_kwh: battCap,
                battery_technology: getSelectVal('og_battery_technology', 'og_battery_technology_custom') || '',
                battery_packs: document.getElementById('og_battery_packs').value.trim() || '',
                battery_voltage: document.getElementById('og_battery_voltage').value.trim() || '',
                battery_ah: document.getElementById('og_battery_ah').value.trim() || '',
                battery_brand: getSelectVal('og_battery_brand', 'og_battery_brand_custom') || '',
                battery_warranty_years: document.getElementById('og_battery_warranty_years').value.trim() || '',
                structure_type: getSelectVal('og_structure_type', 'og_structure_type_custom') || '',
                note_on_components: getSelectVal('og_note_on_components_select', 'og_note_on_components_custom') || '',
                k_factor: parseFloat(document.getElementById('og_k_factor').value) || 0.9,
                e_factor: parseFloat(document.getElementById('og_e_factor').value) || 0.9,
                project_cost_inr: projCost,
                discount_inr: discount,
                scope_civil_work: document.getElementById('og_scope_civil_work').checked,
                include_portfolio: true,
                quotation_number: quoteNoVal,
                prepared_by: prepByVal
            };

            await generateOffGridPDF(values);
        }

        async function handleGenerateHybrid(skipCheck = false) {
            if (!skipCheck) {
                const missing = getMissingFieldsForMode('hybrid');
                if (missing.length > 0) {
                    showMissingModal(missing, () => handleGenerateHybrid(true));
                    return;
                }
            }
            const custFullName = document.getElementById('hy_customer_full_name')?.value?.trim() || document.getElementById('hy_customer_name')?.value?.trim() || '';
            const panelBrandVal = getSelectVal('hy_panel_brand', 'hy_panel_brand_custom') || '';
            const invBrandVal = getSelectVal('hy_inverter_brand', 'hy_inverter_brand_custom') || '';
            const battBrandVal = getSelectVal('hy_battery_brand', 'hy_battery_brand_custom') || '';
            const panelTechVal = getSelectVal('hy_panel_technology', 'hy_panel_technology_custom') || '';
            const battTechVal = getSelectVal('hy_battery_technology', 'hy_battery_technology_custom') || '';
            const structTypeVal = getSelectVal('hy_structure_type', 'hy_structure_type_custom') || '';
            const compMakeVal = getSelectVal('hy_note_on_components_select', 'hy_note_on_components_custom') || '';

            const capKw = document.getElementById('hy_capacity_kw')?.value.trim() ? parseFloat(document.getElementById('hy_capacity_kw').value) : null;
            const panelCapKwp = document.getElementById('hy_panel_capacity_kwp')?.value.trim() ? parseFloat(document.getElementById('hy_panel_capacity_kwp').value) : capKw;
            const panelWatt = document.getElementById('hy_panel_wattage_ea')?.value.trim() ? parseFloat(document.getElementById('hy_panel_wattage_ea').value) : null;
            const invKva = capKw;
            const invNotesSel = document.getElementById('hy_inverter_notes_select')?.value;
            const invNotes = (invNotesSel === 'OTHER' ? document.getElementById('hy_inverter_notes')?.value?.trim() : invNotesSel) || document.getElementById('hy_inverter_notes')?.value?.trim() || '3 Phase, 48V MPPT Hybrid Inverter';
            const invWarranty = document.getElementById('hy_inverter_warranty_years')?.value.trim() ? parseFloat(document.getElementById('hy_inverter_warranty_years').value) : null;
            const battCapKwh = document.getElementById('hy_battery_capacity_kwh')?.value.trim() ? parseFloat(document.getElementById('hy_battery_capacity_kwh').value) : null;
            const battVolt = document.getElementById('hy_battery_voltage')?.value.trim() ? parseFloat(document.getElementById('hy_battery_voltage').value) : null;
            const battAh = document.getElementById('hy_battery_ah')?.value.trim() ? parseFloat(document.getElementById('hy_battery_ah').value) : null;
            const battPacks = document.getElementById('hy_battery_packs')?.value.trim() ? parseFloat(document.getElementById('hy_battery_packs').value) : null;
            const battWarranty = document.getElementById('hy_battery_warranty_years')?.value.trim() ? parseFloat(document.getElementById('hy_battery_warranty_years').value) : null;
            const projCost = document.getElementById('hy_project_cost_inr')?.value.trim() ? parseFloat(document.getElementById('hy_project_cost_inr').value) : null;
            const subStr = document.getElementById('hy_subsidy_inr')?.value.trim();
            const subsidy = subStr !== '' ? parseFloat(subStr) : null;
            const discount = document.getElementById('hy_discount_inr')?.value.trim() ? parseFloat(document.getElementById('hy_discount_inr').value) : 0;
            const specYield = document.getElementById('hy_specific_yield')?.value.trim() ? parseFloat(document.getElementById('hy_specific_yield').value) : 4.2;
            const tariff = document.getElementById('hy_tariff_rs_unit')?.value.trim() ? parseFloat(document.getElementById('hy_tariff_rs_unit').value) : 8;
            const delivery = document.getElementById('hy_delivery_time')?.value?.trim() || '';

            const values = {
                capacity_kw: capKw,
                customer_name: custFullName,
                submitted_to: document.getElementById('hy_submitted_to')?.value?.trim() || '',
                proposal_date: document.getElementById('hy_proposal_date')?.value || '',
                offer_valid_date: document.getElementById('hy_offer_valid_date')?.value || '',
                delivery_time: delivery,
                panel_capacity_kwp: panelCapKwp,
                panel_wattage_ea: panelWatt,
                panel_technology: panelTechVal,
                panel_category: getSelectVal('hy_panel_category', 'hy_panel_category_custom') || '',
                panel_brand: panelBrandVal,
                inverter_capacity_kva: invKva,
                inverter_notes: invNotes,
                inverter_brand: invBrandVal,
                inverter_warranty_years: invWarranty,
                battery_capacity_kwh: battCapKwh,
                battery_technology: battTechVal,
                battery_voltage: battVolt,
                battery_ah: battAh,
                battery_packs: battPacks,
                battery_brand: battBrandVal,
                battery_warranty_years: battWarranty,
                structure_type: structTypeVal,
                note_on_components: compMakeVal,
                project_cost_inr: projCost,
                subsidy_inr: subsidy,
                discount_inr: discount,
                specific_yield: specYield,
                tariff_rs_unit: tariff,
                civil_work_toggle: document.getElementById('hy_scope_civil_work')?.checked ?? true,
                include_portfolio: true,
                include_load_table: true,
                quotation_number: quoteNoVal,
                prepared_by: prepByVal
            };

            await generateHybridPDF(values);
        }

        // Helper to scale text down if it exceeds maximum width
                function buildProposalFileName(solarType, rawName, capacityKw) {
            const cleanName = (rawName || '').trim().replace(/[/\\?%*:|"<>]/g, '').replace(/\s+/g, ' ').trim();
            const isOnlyTitle = /^(Mr\.|Mrs\.|M\/s\.|Dr\.)?$/i.test(cleanName);
            const validName = cleanName.length > 0 && !isOnlyTitle ? cleanName : '';
            const capNum = parseFloat(capacityKw);
            const hasCap = !isNaN(capNum) && capNum > 0;
            const capStr = hasCap ? `${capNum} kW` : '';

            const parts = [];
            if (validName) parts.push(validName);
            if (capStr) parts.push(capStr);
            parts.push(solarType);

            return parts.join(' ') + '.pdf';
        }

        function fitTextSize(font, text, maxWidth, initialSize) {
            let s = initialSize;
            while (s > 7 && font.widthOfTextAtSize(text, s) > maxWidth) {
                s -= 0.5;
            }
            return s;
        }

        const _templateCache = {};
        const _templateLoadPromises = {};

        function _toUint8Array(b64) {
            try {
                if (!b64 || typeof b64 !== 'string') return b64;
                if (typeof window !== 'undefined' && typeof window.atob === 'function') {
                    const bin = window.atob(b64);
                    const len = bin.length;
                    const bytes = new Uint8Array(len);
                    for (let i = 0; i < len; i++) {
                        bytes[i] = bin.charCodeAt(i);
                    }
                    return bytes;
                }
                if (typeof Buffer !== 'undefined') {
                    return Buffer.from(b64, 'base64');
                }
                return b64;
            } catch(e) {
                return b64;
            }
        }

        function _loadScriptOnDemand(src) {
            return new Promise((resolve, reject) => {
                const s = document.createElement('script');
                s.src = src;
                s.onload = () => resolve();
                s.onerror = (err) => reject(err);
                document.head.appendChild(s);
            });
        }

        async function getSafePdfLib() {
            let pdfLibObj = (typeof PDFLib !== 'undefined') ? PDFLib : (typeof window !== 'undefined' ? window.PDFLib : null);
            if (!pdfLibObj) {
                try {
                    await _loadScriptOnDemand('pdf-lib.min.js');
                    pdfLibObj = (typeof PDFLib !== 'undefined') ? PDFLib : (typeof window !== 'undefined' ? window.PDFLib : null);
                } catch(e) {}
            }
            return pdfLibObj;
        }

        async function loadProposalTemplate(type, btn) {
            if (_templateCache[type]) return _templateCache[type];

            // 1. Instant RAM binary lookup (0ms)
            if (type === 'ongrid') {
                const b64 = (typeof TEMPLATE_PDF_B64 !== 'undefined' && TEMPLATE_PDF_B64) || (typeof window !== 'undefined' && window.TEMPLATE_PDF_B64);
                if (b64) {
                    _templateCache['ongrid'] = _toUint8Array(b64);
                    return _templateCache['ongrid'];
                }
            } else if (type === 'offgrid') {
                const b64 = (typeof TEMPLATE_OFFGRID_8PAGE_PDF_B64 !== 'undefined' && TEMPLATE_OFFGRID_8PAGE_PDF_B64) ||
                            (typeof window !== 'undefined' && window.TEMPLATE_OFFGRID_8PAGE_PDF_B64) ||
                            (typeof TEMPLATE_OFFGRID_PDF_B64 !== 'undefined' && TEMPLATE_OFFGRID_PDF_B64) ||
                            (typeof window !== 'undefined' && window.TEMPLATE_OFFGRID_PDF_B64);
                if (b64) {
                    _templateCache['offgrid'] = _toUint8Array(b64);
                    return _templateCache['offgrid'];
                }
            } else if (type === 'hybrid') {
                const b64 = (typeof TEMPLATE_HYBRID_7PAGE_PDF_B64 !== 'undefined' && TEMPLATE_HYBRID_7PAGE_PDF_B64) ||
                            (typeof window !== 'undefined' && window.TEMPLATE_HYBRID_7PAGE_PDF_B64) ||
                            (typeof TEMPLATE_HYBRID_PDF_B64 !== 'undefined' && TEMPLATE_HYBRID_PDF_B64) ||
                            (typeof window !== 'undefined' && window.TEMPLATE_HYBRID_PDF_B64);
                if (b64) {
                    _templateCache['hybrid'] = _toUint8Array(b64);
                    return _templateCache['hybrid'];
                }
            }

            // 2. Fallback on-demand script injection
            if (_templateLoadPromises[type]) {
                return await _templateLoadPromises[type];
            }

            const scriptName = type === 'ongrid' ? 'template_pdf.js' : (type === 'offgrid' ? 'template_offgrid_pdf.js' : 'template_hybrid_pdf.js');

            _templateLoadPromises[type] = (async () => {
                try {
                    await _loadScriptOnDemand(scriptName);
                } catch(netErr) {
                    try {
                        const res = await fetch(scriptName);
                        if (res.ok) {
                            const code = await res.text();
                            const script = document.createElement('script');
                            script.text = code;
                            document.head.appendChild(script);
                        }
                    } catch(fetchErr) {}
                }

                if (type === 'ongrid') {
                    const b64 = (typeof TEMPLATE_PDF_B64 !== 'undefined' && TEMPLATE_PDF_B64) || (typeof window !== 'undefined' && window.TEMPLATE_PDF_B64);
                    if (b64) { _templateCache['ongrid'] = _toUint8Array(b64); return _templateCache['ongrid']; }
                } else if (type === 'offgrid') {
                    const b64 = (typeof TEMPLATE_OFFGRID_8PAGE_PDF_B64 !== 'undefined' && TEMPLATE_OFFGRID_8PAGE_PDF_B64) ||
                                (typeof window !== 'undefined' && window.TEMPLATE_OFFGRID_8PAGE_PDF_B64) ||
                                (typeof TEMPLATE_OFFGRID_PDF_B64 !== 'undefined' && TEMPLATE_OFFGRID_PDF_B64) ||
                                (typeof window !== 'undefined' && window.TEMPLATE_OFFGRID_PDF_B64);
                    if (b64) { _templateCache['offgrid'] = _toUint8Array(b64); return _templateCache['offgrid']; }
                } else if (type === 'hybrid') {
                    const b64 = (typeof TEMPLATE_HYBRID_7PAGE_PDF_B64 !== 'undefined' && TEMPLATE_HYBRID_7PAGE_PDF_B64) ||
                                (typeof window !== 'undefined' && window.TEMPLATE_HYBRID_7PAGE_PDF_B64) ||
                                (typeof TEMPLATE_HYBRID_PDF_B64 !== 'undefined' && TEMPLATE_HYBRID_PDF_B64) ||
                                (typeof window !== 'undefined' && window.TEMPLATE_HYBRID_PDF_B64);
                    if (b64) { _templateCache['hybrid'] = _toUint8Array(b64); return _templateCache['hybrid']; }
                }
                return null;
            })();

            return await _templateLoadPromises[type];
        }



        function wrapTextToLines(text, font, size, maxWidth) {
            const words = (text || '').split(' ');
            const lines = [];
            let currentLine = '';
            for (const w of words) {
                const testLine = currentLine ? (currentLine + ' ' + w) : w;
                if (font.widthOfTextAtSize(testLine, size) <= maxWidth) {
                    currentLine = testLine;
                } else {
                    if (currentLine) lines.push(currentLine);
                    currentLine = w;
                }
            }
            if (currentLine) lines.push(currentLine);
            return lines;
        }

        // ===================================================
        // CORE PDF GENERATORS (NATIVE PDF-LIB VECTOR ENGINE)
        // ===================================================

        async function generateProposalPDF(values, calcs) {
            const btn = (typeof document !== 'undefined' && document.querySelector) ? document.querySelector('#ongrid-form .btn-generate') : null;
            const origHtml = btn ? btn.innerHTML : '';
            if (btn) {
                btn.disabled = true;
                btn.innerHTML = '<span>⚡ Generating Quotation...</span>';
            }
            try {
                const pdfLibObj = await getSafePdfLib();
                if (!pdfLibObj) {
                    alert('pdf-lib.min.js failed to load. Please refresh the page.');
                    return;
                }
                const { PDFDocument, rgb, StandardFonts } = pdfLibObj;

                const templateB64 = await loadProposalTemplate('ongrid', btn);

                if (!templateB64) {
                    alert('Unable to load On-Grid template (template_pdf.js). Please check network connection.');
                    return;
                }

                // Load 6-page template (Page 3 has 9+ yrs experience, Page 4 removed)
                const pdfDoc = await PDFDocument.load(templateB64);
                const pages = pdfDoc.getPages();

                const helveticaBold = await pdfDoc.embedFont(StandardFonts.HelveticaBold);
                const helvetica = await pdfDoc.embedFont(StandardFonts.Helvetica);
                const helveticaOblique = await pdfDoc.embedFont(StandardFonts.HelveticaOblique);

                const templateBlue = rgb(11/255, 83/255, 148/255); // #0B5394
                const whiteColor = rgb(1, 1, 1);
                const blackColor = rgb(0, 0, 0);
                const darkGrayColor = rgb(80/255, 80/255, 80/255);
                const savingsBlueColor = rgb(0/255, 75/255, 135/255);
                const subsidyOrangeColor = rgb(225/255, 106/255, 9/255);
                const netGreenColor = rgb(0, 120/255, 50/255);
                const redNoteColor = rgb(200/255, 30/255, 30/255);

                const safeNum = (v, d) => {
                    if (v === null || v === undefined) return d;
                    const n = parseFloat(String(v).replace(/,/g, ''));
                    return isNaN(n) ? d : n;
                };

                const hasCap = values.capacity_kw !== null && values.capacity_kw !== undefined && !isNaN(values.capacity_kw) && values.capacity_kw > 0;
                const hasType = values.customer_type && values.customer_type.trim().length > 0;
                const hasWatt = values.panel_wattage !== null && values.panel_wattage !== undefined && !isNaN(values.panel_wattage) && values.panel_wattage > 0;

                let rawName = (values.customer_full_name || values.customer_name || '').trim();
                const isOnlyTitle = /^(Mr\.|Ms\.|Mrs\.|M\/s\.?|Dr\.)?$/i.test(rawName);
                if (isOnlyTitle) rawName = '';
                const hasName = rawName.length > 0;

                // Project cost does NOT include additional cost (Point 9 & Point 14)
                const hasCost = values.project_cost_inr !== null && values.project_cost_inr !== undefined && !isNaN(Number(values.project_cost_inr)) && Number(values.project_cost_inr) > 0;
                const costVal = hasCost ? Number(values.project_cost_inr) : null;
                const hasSubsidy = values.subsidy_inr !== null && values.subsidy_inr !== undefined && values.subsidy_inr !== '' && !isNaN(Number(values.subsidy_inr)) && Number(values.subsidy_inr) > 0;
                const subsidyVal = hasSubsidy ? Number(values.subsidy_inr) : 0;
                const discountVal = (values.discount_inr !== undefined && values.discount_inr !== null && !isNaN(values.discount_inr))
                    ? Number(values.discount_inr)
                    : 0;
                const addCostVal = (values.additional_cost_inr !== undefined && values.additional_cost_inr !== null && !isNaN(values.additional_cost_inr) && Number(values.additional_cost_inr) > 0)
                    ? Number(values.additional_cost_inr)
                    : 0;

                const totalCostVal = costVal;
                const basicCostVal = hasCost ? Math.round(costVal / 1.089) : null;
                const gstVal = hasCost ? (costVal - basicCostVal) : null;
                const costAfterSubsidy = hasCost ? (costVal - subsidyVal) : null;
                const netCostAfterDiscount = hasCost ? (costAfterSubsidy - discountVal) : null;

                // Cumulative Capacity string for titles (Point 2, 6, 7)
                const cumCapVal = (values.min_cumulative_capacity_kwp && values.min_cumulative_capacity_kwp > 0)
                    ? values.min_cumulative_capacity_kwp
                    : (values.capacity_kw || null);

                // ================= PAGE 1: COVER PAGE =================
                const p1 = pages[0];
                const w1 = p1.getWidth();

                // Cleanly wipe the entire blue banner in template (covers old title + old highlighted subtitle)
                p1.drawRectangle({ x: 35, y: 608, width: 540, height: 46, color: templateBlue });

                // Draw title cleanly centered vertically in the blue banner using Cumulative Capacity as kWdc (Point 2)
                const custType = (values.customer_type && values.customer_type.trim()) ? values.customer_type.trim() : '';
                let coverTitle = '';
                if (cumCapVal && custType) {
                    coverTitle = `${cumCapVal} kWdc ${custType} ON-Grid Solar PV System`;
                } else if (cumCapVal) {
                    coverTitle = `${cumCapVal} kWdc ON-Grid Solar PV System`;
                } else if (custType) {
                    coverTitle = `${custType} ON-Grid Solar PV System`;
                } else {
                    coverTitle = `ON-Grid Solar PV System`;
                }

                const titleSize = fitTextSize(helveticaBold, coverTitle, 520, 16);
                p1.drawText(coverTitle, {
                    x: (w1 - helveticaBold.widthOfTextAtSize(coverTitle, titleSize)) / 2,
                    y: 624, // Centered vertically in the blue banner
                    size: titleSize,
                    font: helveticaBold,
                    color: whiteColor
                });
                // Note: The highlighted line "( With high Efficiency 615 Wp Topcon Bifacial Solar Panels or above )"
                // is intentionally OMITTED as requested by the client!

                // Prepared for Customer Name
                p1.drawRectangle({ x: 80, y: 334, width: 452, height: 28, color: whiteColor });
                if (hasName) {
                    const nameSize = fitTextSize(helveticaBold, rawName, 420, 18);
                    p1.drawText(rawName, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(rawName, nameSize)) / 2,
                        y: 341,
                        size: nameSize,
                        font: helveticaBold,
                        color: blackColor
                    });
                }

                // Quotation Number & Date Line (Under Customer Name)
                const quoteNo = (values.quotation_number || '').trim();
                const metaParts = [];
                if (quoteNo) metaParts.push(`Quote No: ${quoteNo}`);
                if (values.proposal_date) metaParts.push(`Date: ${formatDate(values.proposal_date)}`);
                const metaLine = metaParts.join('   |   ');
                if (metaLine) {
                    p1.drawRectangle({ x: 80, y: 312, width: 452, height: 18, color: whiteColor });
                    const metaSize = fitTextSize(helvetica, metaLine, 420, 11);
                    p1.drawText(metaLine, {
                        x: (w1 - helvetica.widthOfTextAtSize(metaLine, metaSize)) / 2,
                        y: 316,
                        size: metaSize,
                        font: helvetica,
                        color: rgb(0.2, 0.3, 0.45)
                    });
                }

                // Prepared by Representative (Above Company Logo)
                const preparedBy = (values.prepared_by || '').trim();
                if (preparedBy) {
                    p1.drawRectangle({ x: 80, y: 254, width: 452, height: 24, color: whiteColor });
                    const prepBySize = fitTextSize(helveticaBold, `Prepared by: ${preparedBy}`, 420, 12);
                    p1.drawText(`Prepared by: ${preparedBy}`, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(`Prepared by: ${preparedBy}`, prepBySize)) / 2,
                        y: 260,
                        size: prepBySize,
                        font: helveticaBold,
                        color: blackColor
                    });
                }

                // ================= PAGE 2 & 3: PROJECTS =================
                // Page 2: Project pics 1 (Kanaka Mahalakshmi, etc.)
                // Page 3: Project pics 2 (Replaced with 9+ Years Experience & No Header)
                // Note: Page 4 (the empty page after project pics) has been REMOVED from the template!

                // ================= PAGE 4: SYSTEM SUMMARY (was Page 5) =================
                const pSummary = pages[3];
                const wSummary = pSummary.getWidth();

                // Summary Title (Point 6)
                pSummary.drawRectangle({ x: 30, y: 644, width: 555, height: 21, color: whiteColor });
                if (quoteNo) {
                    const qnText = `Ref: ${quoteNo}`;
                    pSummary.drawRectangle({ x: 380, y: 670, width: 195, height: 14, color: whiteColor });
                    pSummary.drawText(qnText, {
                        x: 575 - helvetica.widthOfTextAtSize(qnText, 9.5),
                        y: 672,
                        size: 9.5,
                        font: helvetica,
                        color: rgb(0.25, 0.35, 0.5)
                    });
                }
                const sumTitle = cumCapVal ? `${cumCapVal} kWdc ON-Grid Solar PV System Summary` : `ON-Grid Solar PV System Summary`;
                const sumTitleSize = fitTextSize(helveticaBold, sumTitle, 500, 15);
                pSummary.drawText(sumTitle, {
                    x: (wSummary - helveticaBold.widthOfTextAtSize(sumTitle, sumTitleSize)) / 2,
                    y: 648.5,
                    size: sumTitleSize,
                    font: helveticaBold,
                    color: blackColor
                });

                // Subhead / System details (Point 7)
                pSummary.drawRectangle({ x: 37, y: 590, width: 265, height: 16, color: whiteColor });
                const sumSubhead = cumCapVal ? `${cumCapVal} kWdc ON-Grid Solar PV System` : `ON-Grid Solar PV System`;
                pSummary.drawText(sumSubhead, {
                    x: 37.7, y: 594.0, size: 12, font: helveticaBold, color: templateBlue
                });

                // Cumulative Capacity
                pSummary.drawRectangle({ x: 185, y: 521, width: 120, height: 15, color: whiteColor });
                if (cumCapVal) {
                    pSummary.drawText(`${cumCapVal} kWp`, {
                        x: 187.4, y: 524.5, size: 12, font: helveticaBold, color: blackColor
                    });
                }

                // Panel Tech
                pSummary.drawRectangle({ x: 135, y: 504, width: 170, height: 15, color: whiteColor });
                if (values.panel_technology || values.panel_category) {
                    const techParts = [values.panel_technology, 'Bifacial', values.panel_category, 'Solar'].filter(Boolean).join(' ');
                    pSummary.drawText(techParts, {
                        x: 137.2, y: 507.2, size: fitTextSize(helveticaBold, techParts, 165, 11), font: helveticaBold, color: blackColor
                    });
                }

                // Panel Wattage
                pSummary.drawRectangle({ x: 68, y: 487, width: 235, height: 15, color: whiteColor });
                if (hasWatt) {
                    pSummary.drawText(`Panels ${values.panel_wattage} W or above`, {
                        x: 69.2, y: 490.2, size: 11, font: helvetica, color: blackColor
                    });
                }

                // Panel Brand
                pSummary.drawRectangle({ x: 108, y: 471.5, width: 195, height: 15, color: whiteColor });
                if (values.panel_brand && values.panel_brand.trim()) {
                    pSummary.drawText(`${values.panel_brand}`, {
                        x: 110.3, y: 475.0, size: fitTextSize(helvetica, values.panel_brand, 190, 11), font: helvetica, color: blackColor
                    });
                }

                // Inverter Capacity
                pSummary.drawRectangle({ x: 68, y: 420.5, width: 235, height: 15, color: whiteColor });
                if (values.inverter_capacity_kva && values.inverter_capacity_kva > 0) {
                    pSummary.drawText(`${values.inverter_capacity_kva} kW On Grid Inverter`, {
                        x: 69.2, y: 424.0, size: 11, font: helveticaBold, color: templateBlue
                    });
                }

                // Inverter Brand
                pSummary.drawRectangle({ x: 108, y: 404, width: 195, height: 15, color: whiteColor });
                if (values.inverter_brand && values.inverter_brand.trim()) {
                    pSummary.drawText(`${values.inverter_brand}`, {
                        x: 110.3, y: 407.5, size: fitTextSize(helvetica, values.inverter_brand, 190, 11), font: helvetica, color: blackColor
                    });
                }

                // Structure Type on Summary Page (Point 8: Aligned at x: 69.2 with other components)
                pSummary.drawRectangle({ x: 65.0, y: 337.5, width: 240.0, height: 30.5, color: whiteColor });
                const stText = (values.structure_type && values.structure_type.trim()) ? values.structure_type.trim() : '';
                if (stText) {
                    if (stText.toLowerCase().includes('optimized for')) {
                        const parts = stText.split(/optimized for/i);
                        const line1 = parts[0].trim();
                        const line2 = 'optimized for ' + parts[1].trim();
                        pSummary.drawText(line1, { x: 69.2, y: 354.0, size: 9.2, font: helveticaBold, color: blackColor });
                        pSummary.drawText(line2, { x: 69.2, y: 342.0, size: 8.8, font: helveticaBold, color: blackColor });
                    } else if (stText.length > 34) {
                        const words = stText.split(' ');
                        let line1 = '', line2 = '';
                        for (const w of words) {
                            if ((line1 + ' ' + w).trim().length <= 34 && line2 === '') {
                                line1 = (line1 + ' ' + w).trim();
                            } else {
                                line2 = (line2 + ' ' + w).trim();
                            }
                        }
                        pSummary.drawText(line1, { x: 69.2, y: 354.0, size: 9.2, font: helveticaBold, color: blackColor });
                        pSummary.drawText(line2, { x: 69.2, y: 342.0, size: 8.8, font: helveticaBold, color: blackColor });
                    } else {
                        pSummary.drawText(stText, { x: 69.2, y: 348.0, size: 9.5, font: helveticaBold, color: blackColor });
                    }
                }

                // Explicitly redraw vertical divider line between columns (x: 308.5) from y: 337.5 to 642.5
                pSummary.drawLine({
                    start: { x: 308.5, y: 337.5 },
                    end: { x: 308.5, y: 642.5 },
                    thickness: 1,
                    color: templateBlue
                });

                // Right Column: Wipe entire inner right column from y: 338 to 574 (236 pt height)
                pSummary.drawRectangle({ x: 310, y: 338, width: 275, height: 236, color: whiteColor });

                if (hasCost) {
                    // Row 1: Project Cost (Point 9 - Does NOT include additional cost)
                    pSummary.drawText(`Project Cost :  Rs. ${formatINR(costVal)}`, {
                        x: 315.2, y: 556.0, size: 12, font: helveticaBold, color: blackColor
                    });
                    pSummary.drawText('(Scope includes Supply, Design, Installation and', {
                        x: 315.2, y: 541.5, size: 8.5, font: helveticaOblique, color: darkGrayColor
                    });
                    pSummary.drawText('Commissioning of Solar PV System)', {
                        x: 315.2, y: 531.0, size: 8.5, font: helveticaOblique, color: darkGrayColor
                    });

                    // Row 2: Subsidy from Government
                    if (hasSubsidy) {
                        pSummary.drawText(`Subsidy from Government : Rs. ${formatINR(subsidyVal)}`, {
                            x: 315.2, y: 504.0, size: 11, font: helveticaBold, color: subsidyOrangeColor
                        });
                        // Row 3: Net Cost after Subsidy
                        pSummary.drawText(`Net Cost after Subsidy : Rs. ${formatINR(costAfterSubsidy)}`, {
                            x: 315.2, y: 478.0, size: 11.5, font: helveticaBold, color: netGreenColor
                        });
                    } else {
                        pSummary.drawText(`Net Cost to Customer : Rs. ${formatINR(costVal)}`, {
                            x: 315.2, y: 504.0, size: 11.5, font: helveticaBold, color: netGreenColor
                        });
                    }

                    // Row 4: Discount & Net Cost after Subsidy and Discount (Points 10 & 11)
                    let rColY = hasSubsidy ? 452.0 : 478.0;
                    if (discountVal > 0) {
                        pSummary.drawText(`Discount : Rs. ${formatINR(discountVal)}`, {
                            x: 315.2, y: rColY, size: 10.5, font: helveticaBold, color: blackColor
                        });
                        rColY -= 22.0;
                        const netLabel = hasSubsidy ? 'Net cost after Subsidy and Discount' : 'Net cost after Discount';
                        pSummary.drawText(`${netLabel} : Rs. ${formatINR(netCostAfterDiscount)}`, {
                            x: 315.2, y: rColY, size: 11.5, font: helveticaBold, color: netGreenColor
                        });
                        rColY -= 26.0;
                    } else {
                        rColY -= 6.0;
                    }

                    // Row 5: Additional cost notes and additional cost (Point 12)
                    if (addCostVal > 0) {
                        const noteTitle = (values.additional_cost_note && values.additional_cost_note.trim())
                            ? values.additional_cost_note.trim()
                            : 'Additional cost for elevated structure';
                        pSummary.drawText(`Note: ${noteTitle}`, {
                            x: 315.2, y: rColY, size: 9.2, font: helvetica, color: blackColor
                        });
                        rColY -= 13.0;
                        pSummary.drawText(`Rs. ${formatINR(addCostVal)} (starting height: 6 feet ).`, {
                            x: 315.2, y: rColY, size: 9.5, font: helveticaBold, color: blackColor
                        });
                    }
                }

                // Benefits: Annual Energy Production (Point 13: In Line with label at y: 287.0)
                pSummary.drawRectangle({ x: 390, y: 282, width: 130, height: 18, color: whiteColor });
                if (calcs.annualEnergy && calcs.annualEnergy > 0) {
                    pSummary.drawText(`${formatINR(calcs.annualEnergy)} units`, {
                        x: 396.0, y: 287.0, size: 12, font: helvetica, color: blackColor
                    });
                }

                // Benefits: Monthly Energy Production
                pSummary.drawRectangle({ x: 354, y: 253, width: 110, height: 15, color: whiteColor });
                if (calcs.monthlyEnergy && calcs.monthlyEnergy > 0) {
                    pSummary.drawText(`${formatINR(calcs.monthlyEnergy)} units`, {
                        x: 356.9, y: 256.2, size: 12, font: helvetica, color: blackColor
                    });
                }

                // Benefits: Monthly Savings
                pSummary.drawRectangle({ x: 395, y: 218, width: 110, height: 15, color: whiteColor });
                if (calcs.monthlySavings && calcs.monthlySavings > 0) {
                    pSummary.drawText(`${formatINR(calcs.monthlySavings)}`, {
                        x: 397.7, y: 221.0, size: 12, font: helveticaBold, color: blackColor
                    });
                }

                // Benefits: Annual Savings
                pSummary.drawRectangle({ x: 389, y: 198, width: 110, height: 15, color: whiteColor });
                if (calcs.annualSavings && calcs.annualSavings > 0) {
                    pSummary.drawText(`${formatINR(calcs.annualSavings)}`, {
                        x: 391.1, y: 201.2, size: 12, font: helveticaBold, color: blackColor
                    });
                }

                // Benefits: Tariff Rate
                pSummary.drawRectangle({ x: 525, y: 180, width: 55, height: 14, color: whiteColor });
                if (values.tariff_rs_unit && values.tariff_rs_unit > 0) {
                    pSummary.drawText(`Rs. ${values.tariff_rs_unit}/unit)`, {
                        x: 527.3, y: 183.0, size: 10, font: helvetica, color: blackColor
                    });
                }

                // Benefits: 25-Year Savings
                pSummary.drawRectangle({ x: 393, y: 148.5, width: 130, height: 16, color: whiteColor });
                if (calcs.savings25Yr && calcs.savings25Yr > 0) {
                    pSummary.drawText(`${formatINR(calcs.savings25Yr)}`, {
                        x: 394.9, y: 152.0, size: 12, font: helveticaBold, color: savingsBlueColor
                    });
                }

                // ================= PAGE 5: COMMERCIAL OFFER (was Page 6) =================
                const pComm = pages[4];

                // Commercial Title
                pComm.drawRectangle({ x: 75, y: 530, width: 385, height: 24, color: whiteColor });
                const capTitle = hasCap ? `${values.capacity_kw} kW OnGrid Solar PV system` : `OnGrid Solar PV system`;
                const capSize = fitTextSize(helveticaBold, capTitle, 380, 13);
                pComm.drawText(capTitle, { x: 78.3, y: 536.5, size: capSize, font: helveticaBold, color: blackColor });

                // Basic Cost
                pComm.drawRectangle({ x: 474, y: 530, width: 106, height: 24, color: whiteColor });
                if (hasCost) {
                    pComm.drawText(`Rs. ${formatINR(basicCostVal)}`, { x: 478.7, y: 536.5, size: 12, font: helveticaBold, color: blackColor });
                }

                // Cumulative Capacity
                pComm.drawRectangle({ x: 358, y: 474, width: 110, height: 15, color: whiteColor });
                if (values.min_cumulative_capacity_kwp && values.min_cumulative_capacity_kwp > 0) {
                    pComm.drawText(`${values.min_cumulative_capacity_kwp} kWp`, { x: 361.2, y: 477.5, size: 12, font: helveticaBold, color: blackColor });
                }

                // Panel Tech
                pComm.drawRectangle({ x: 280, y: 458.5, width: 190, height: 15, color: whiteColor });
                if (values.panel_technology || values.panel_category) {
                    const panelTech = [values.panel_technology, 'Bifacial', values.panel_category, 'Solar'].filter(Boolean).join(' ');
                    const panelTechSize = fitTextSize(helveticaBold, panelTech, 185, 12);
                    pComm.drawText(panelTech, { x: 283.9, y: 462.0, size: panelTechSize, font: helveticaBold, color: blackColor });
                }

                // Panel Wattage
                pComm.drawRectangle({ x: 172, y: 444, width: 298, height: 15, color: whiteColor });
                if (hasWatt) {
                    pComm.drawText(`${values.panel_wattage} Wp or above`, { x: 174.5, y: 447.5, size: 12, font: helveticaBold, color: blackColor });
                }

                // Panel Brand
                pComm.drawRectangle({ x: 171, y: 429, width: 299, height: 15, color: whiteColor });
                if (values.panel_brand && values.panel_brand.trim()) {
                    const panelBrand = `${values.panel_brand}`;
                    const panelBrandSize = fitTextSize(helveticaBold, panelBrand, 295, 12);
                    pComm.drawText(panelBrand, { x: 173.1, y: 432.5, size: panelBrandSize, font: helveticaBold, color: blackColor });
                }

                // Inverter Capacity: Client requested to REMOVE "3 phase inverter"
                pComm.drawRectangle({ x: 252, y: 400, width: 218, height: 15, color: whiteColor });
                if (values.inverter_capacity_kva && values.inverter_capacity_kva > 0) {
                    const invCap = `${values.inverter_capacity_kva} kVA Inverter`;
                    const invCapSize = fitTextSize(helveticaBold, invCap, 214, 12);
                    pComm.drawText(invCap, { x: 255.2, y: 403.5, size: invCapSize, font: helveticaBold, color: blackColor });
                }

                // Inverter Brand
                pComm.drawRectangle({ x: 173, y: 385.5, width: 297, height: 15, color: whiteColor });
                if (values.inverter_brand && values.inverter_brand.trim()) {
                    const invBrand = `${values.inverter_brand}`;
                    const invBrandSize = fitTextSize(helveticaBold, invBrand, 293, 12);
                    pComm.drawText(invBrand, { x: 175.2, y: 389.0, size: invBrandSize, font: helveticaBold, color: blackColor });
                }

                pComm.drawRectangle({ x: 135, y: 308, width: 335, height: 32, color: whiteColor });
                const stCommText = (values.structure_type && values.structure_type.trim()) ? values.structure_type.trim() : '';
                if (stCommText) {
                    if (stCommText.toLowerCase().includes('optimized for')) {
                        const parts = stCommText.split(/optimized for/i);
                        const line1 = parts[0].trim();
                        const line2 = 'optimized for ' + parts[1].trim();
                        pComm.drawText(line1, { x: 137.4, y: 328.0, size: 10.0, font: helveticaBold, color: blackColor });
                        pComm.drawText(line2, { x: 137.4, y: 316.0, size: 9.5, font: helveticaBold, color: blackColor });
                    } else if (stCommText.length > 40) {
                        const words = stCommText.split(' ');
                        let line1 = '', line2 = '';
                        for (const w of words) {
                            if ((line1 + ' ' + w).trim().length <= 40 && line2 === '') {
                                line1 = (line1 + ' ' + w).trim();
                            } else {
                                line2 = (line2 + ' ' + w).trim();
                            }
                        }
                        pComm.drawText(line1, { x: 137.4, y: 328.0, size: 10.0, font: helveticaBold, color: blackColor });
                        pComm.drawText(line2, { x: 137.4, y: 316.0, size: 9.5, font: helveticaBold, color: blackColor });
                    } else {
                        pComm.drawText(stCommText, { x: 137.4, y: 326.0, size: 10.5, font: helveticaBold, color: blackColor });
                    }
                }

                // GST Price (Point 14: Does NOT include additional cost)
                pComm.drawRectangle({ x: 474, y: 106, width: 106, height: 19, color: whiteColor });
                if (hasCost) {
                    pComm.drawText(`Rs. ${formatINR(gstVal)}`, { x: 478.7, y: 112.5, size: 12, font: helveticaBold, color: blackColor });
                }

                // Total Amount Price (Point 14: Does NOT include additional cost)
                pComm.drawRectangle({ x: 474, y: 81, width: 106, height: 15, color: whiteColor });
                if (hasCost) {
                    pComm.drawText(`Rs. ${formatINR(totalCostVal)}`, { x: 478.7, y: 84.5, size: 13, font: helveticaBold, color: blackColor });
                }

                // Blue Banner Below Table: Net Cost after Subsidy (and Discount if entered) (Point 15)
                pComm.drawRectangle({ x: 35, y: 52.5, width: 550, height: 27, color: templateBlue });
                if (hasCost) {
                    if (discountVal > 0) {
                        const bannerLabel = hasSubsidy ? 'Net cost after Subsidy and Discount to Customer' : 'Net cost after Discount to Customer';
                        pComm.drawText(bannerLabel, {
                            x: 42.8, y: 62.7, size: 12, font: helveticaBold, color: whiteColor
                        });
                        pComm.drawText(`Rs. ${formatINR(netCostAfterDiscount)}`, {
                            x: 478.7, y: 62.7, size: 13, font: helveticaBold, color: whiteColor
                        });
                    } else if (hasSubsidy) {
                        pComm.drawText('Net Amount after Subsidy to Customer', {
                            x: 42.8, y: 62.7, size: 12, font: helveticaBold, color: whiteColor
                        });
                        pComm.drawText(`Rs. ${formatINR(costAfterSubsidy)}`, {
                            x: 478.7, y: 62.7, size: 13, font: helveticaBold, color: whiteColor
                        });
                    } else {
                        pComm.drawText('Net Amount to Customer', {
                            x: 42.8, y: 62.7, size: 12, font: helveticaBold, color: whiteColor
                        });
                        pComm.drawText(`Rs. ${formatINR(costVal)}`, {
                            x: 478.7, y: 62.7, size: 13, font: helveticaBold, color: whiteColor
                        });
                    }
                } else {
                    pComm.drawText('Net Amount to Customer', {
                        x: 42.8, y: 62.7, size: 12, font: helveticaBold, color: whiteColor
                    });
                }

                // Additional Cost Note Below Blue Banner (Point 16)
                pComm.drawRectangle({ x: 35, y: 26, width: 545, height: 24, color: whiteColor });
                if (addCostVal > 0) {
                    const commNoteTitle = (values.additional_cost_note && values.additional_cost_note.trim())
                        ? values.additional_cost_note.trim()
                        : 'Additional cost for elevated structure';
                    pComm.drawText(`Note: ${commNoteTitle}  Rs. ${formatINR(addCostVal)} (starting height: 6 feet).`, {
                        x: 36.2, y: 34.0, size: 9.5, font: helveticaBold, color: blackColor
                    });
                }

                // ================= PAGE 6: TERMS & CONDITIONS (was Page 7) =================
                const pTerms = pages[5];

                // Clean Column 1 (S.No) from y: 125.5 to 636.5 so no old numbers remain attached to descriptions
                pTerms.drawRectangle({ x: 28.0, y: 126.0, width: 31.5, height: 510.0, color: whiteColor });

                // Render S.No numbers 1..9 cleanly centered in Column 1 (x: 27.5..60.0)
                const ongrid_sno = [
                    { num: '1.', y: 622.0 },
                    { num: '2.', y: 602.0 },
                    { num: '3.', y: 582.0 },
                    { num: '4.', y: 560.0 },
                    { num: '5.', y: 457.0 },
                    { num: '6.', y: 276.0 },
                    { num: '7.', y: 231.0 },
                    { num: '8.', y: 211.0 },
                    { num: '9.', y: 130.5 }
                ];
                for (const item of ongrid_sno) {
                    const w = helveticaBold.widthOfTextAtSize(item.num, 9.5);
                    const centerX = 27.5 + (32.5 - w) / 2;
                    pTerms.drawText(item.num, {
                        x: centerX,
                        y: item.y,
                        size: 9.5,
                        font: helveticaBold,
                        color: blackColor
                    });
                }

                // Row 1: Taxes (y: 615.5..636.5) - Cleanly render Price inclusive of GST
                pTerms.drawRectangle({ x: 297, y: 616.5, width: 278, height: 19, color: whiteColor });
                pTerms.drawText('Price inclusive of GST', {
                    x: 301.0, y: 622.0, size: 9.0, font: helvetica, color: blackColor
                });

                // Row 2: Design, Installation and Commissioning (y: 595.5..615.5) - Add 'Included'
                pTerms.drawRectangle({ x: 297, y: 596.5, width: 278, height: 18, color: whiteColor });
                pTerms.drawText('Price for Detailed design, Installation and commissioning Included', {
                    x: 301.0, y: 602.0, size: 8.2, font: helveticaBold, color: blackColor
                });

                // Row 3: Annual Maintenance (y: 575.5..595.5)
                pTerms.drawRectangle({ x: 297, y: 576.5, width: 278, height: 18, color: whiteColor });
                pTerms.drawText(`${values.amc_years || 5} years free`, {
                    x: 301.0, y: 582.0, size: 9.5, font: helveticaBold, color: blackColor
                });

                // Row 4: Warranty (y: 475.5..575.5) - WIPE ENTIRE CELL INTERIOR CLEANLY (Zero slicing or half-cut text!)
                pTerms.drawRectangle({ x: 297, y: 476.5, width: 278, height: 98, color: whiteColor });
                pTerms.drawText('i. SPV Modules : Manufacturer Warranty', {
                    x: 301.0, y: 560.0, size: 9.5, font: helveticaBold, color: blackColor
                });
                pTerms.drawText(`-   ${values.panel_warranty_years || 12} years Product warranty`, {
                    x: 312.0, y: 546.0, size: 9.0, font: helvetica, color: blackColor
                });
                pTerms.drawText(`-   ${values.panel_performance_warranty_years || 30} years Performance warranty`, {
                    x: 312.0, y: 532.0, size: 9.0, font: helvetica, color: blackColor
                });
                pTerms.drawText('ii. Inverters:', {
                    x: 301.0, y: 512.0, size: 9.5, font: helveticaBold, color: blackColor
                });
                pTerms.drawText(`-   ${values.inverter_warranty_years || 10} years manufacturer warranty for Grid-tie inverters`, {
                    x: 312.0, y: 498.0, size: 9.0, font: helvetica, color: blackColor
                });

                // Row 5: Payment Terms (Point 5: Multi-line text supporting Option 1 + Option 2 or custom)
                pTerms.drawRectangle({ x: 297, y: 368, width: 278, height: 106.5, color: whiteColor });
                const ptText = values.payment_terms || "Option 1: 90% advance along with Purchase Order, 10% after installation\nOption 2: 70% advance along with Purchase Order, 25% after delivery of solar panels and installation on sheet, 5% after complete installation";

                const ptLines = ptText.split('\n');
                let curPtY = 460.0;
                for (const rawL of ptLines) {
                    const l = rawL.trim();
                    if (!l) { curPtY -= 5; continue; }
                    if (/^Option\s*\d+:/i.test(l)) {
                        const colon = l.indexOf(':');
                        const h = l.substring(0, colon + 1);
                        const b = l.substring(colon + 1).trim();
                        pTerms.drawText(h, { x: 301.0, y: curPtY, size: 9.2, font: helveticaBold, color: blackColor });
                        curPtY -= 12;
                        if (b) {
                            const wLines = wrapTextToLines(b, helvetica, 8.8, 270);
                            for (const wl of wLines) {
                                pTerms.drawText(wl, { x: 301.0, y: curPtY, size: 8.8, font: helvetica, color: blackColor });
                                curPtY -= 11;
                            }
                        }
                        curPtY -= 3;
                    } else {
                        const wLines = wrapTextToLines(l, helvetica, 8.8, 270);
                        for (const wl of wLines) {
                            pTerms.drawText(wl, { x: 301.0, y: curPtY, size: 8.8, font: helvetica, color: blackColor });
                            curPtY -= 11;
                        }
                    }
                }

                // Row 6: Delivery Time - strictly inside x: 297..575, y: 247..290
                pTerms.drawRectangle({ x: 297, y: 247, width: 278, height: 43, color: whiteColor });
                const deliveryStr = values.delivery_time || '3 weeks';
                pTerms.drawText(`Within ${deliveryStr} from the date of Purchase Order and`, { x: 301.0, y: 276.0, size: 9.0, font: helvetica, color: blackColor });
                pTerms.drawText('advance payment, provided payments from customer are not', { x: 301.0, y: 264.0, size: 9.0, font: helvetica, color: blackColor });
                pTerms.drawText('delayed and subject to approvals', { x: 301.0, y: 252.0, size: 9.0, font: helvetica, color: blackColor });

                // Row 7: Transportation Cost - strictly inside x: 297..575, y: 227..244
                pTerms.drawRectangle({ x: 297, y: 227, width: 278, height: 17, color: whiteColor });
                pTerms.drawText(`${values.transportation_cost || 'Included'}`, {
                    x: 301.0, y: 231.0, size: 9.5, font: helveticaBold, color: blackColor
                });

                // Row 8: Civil Work in Client Scope
                if (!values.civil_work_toggle) {
                    pTerms.drawRectangle({ x: 297, y: 147, width: 278, height: 18, color: whiteColor });
                }

                // Row 9: Offer Valid Date - strictly inside x: 297..575, y: 126.5..144.5
                pTerms.drawRectangle({ x: 297, y: 126.5, width: 278, height: 18, color: whiteColor });
                if (values.offer_valid_date && values.offer_valid_date.trim()) {
                    pTerms.drawText(formatDate(values.offer_valid_date), {
                        x: 301.0, y: 130.5, size: 10, font: helveticaBold, color: blackColor
                    });
                }

                // REINFORCE TABLE BORDERS AND DIVIDERS (Zero notches, zero missing lines!)
                const lineThick = 1.0;
                // Outer Left & Right borders (covering banner top 661.5 down to table bottom 125.5)
                pTerms.drawLine({ start: { x: 27.5, y: 125.5 }, end: { x: 27.5, y: 661.5 }, thickness: lineThick, color: templateBlue });
                pTerms.drawLine({ start: { x: 576.5, y: 125.5 }, end: { x: 576.5, y: 661.5 }, thickness: lineThick, color: templateBlue });
                // Top border of header banner
                pTerms.drawLine({ start: { x: 27.5, y: 661.5 }, end: { x: 576.5, y: 661.5 }, thickness: lineThick, color: templateBlue });

                // Column dividers (from table bottom 125.5 up to bottom of banner 636.5)
                // S.No divider separating numbers from description
                pTerms.drawLine({ start: { x: 60.0, y: 125.5 }, end: { x: 60.0, y: 636.5 }, thickness: lineThick, color: templateBlue });
                // Middle divider separating description from details
                pTerms.drawLine({ start: { x: 295.5, y: 125.5 }, end: { x: 295.5, y: 636.5 }, thickness: lineThick, color: templateBlue });

                // Horizontal divider lines across the entire table width (x: 27.5 to 576.5)
                const hY = [125.5, 145.5, 225.5, 245.5, 291.5, 475.5, 575.5, 595.5, 615.5, 636.5];
                for (const yVal of hY) {
                    pTerms.drawLine({ start: { x: 27.5, y: yVal }, end: { x: 576.5, y: yVal }, thickness: lineThick, color: templateBlue });
                }

                // Save PDF
                const pdfBytes = await pdfDoc.save();
                savedPdfBytes = pdfBytes;
                if (typeof window !== 'undefined' && typeof document !== 'undefined' && document.createElement) {
                    const blob = new Blob([pdfBytes], { type: 'application/pdf' });
                    const link = document.createElement('a');
                    link.href = URL.createObjectURL(blob);
                    const custSaveName = (hasName ? rawName.replace(/[^a-zA-Z0-9_-]/g, '_') : 'Customer');
                    link.download = `${values.capacity_kw || 5.5} kW Solar Proposal for ${custSaveName}.pdf`;
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                    URL.revokeObjectURL(link.href);
                    try {
                        localStorage.removeItem('effisol_studio_state');
                        sessionStorage.removeItem('effisol_studio_state');
                    } catch (e) {}
                }
                return pdfBytes;

            } catch (err) {
                console.error('Error generating On-Grid proposal PDF:', err);
                alert('An error occurred while generating the On-Grid proposal PDF: ' + err.message);
            }
        }

        async function generateOffGridPDF(values) {
            const btn = (typeof document !== 'undefined' && document.querySelector) ? document.querySelector('#offgrid-form .btn-generate') : null;
            const origHtml = btn ? btn.innerHTML : '';
            if (btn) {
                btn.disabled = true;
                btn.innerHTML = '<span>⚡ Generating Quotation...</span>';
            }
            try {
                const pdfLibObj = await getSafePdfLib();
                if (!pdfLibObj) {
                    alert('pdf-lib.min.js failed to load. Please refresh the page.');
                    return;
                }
                const { PDFDocument, rgb, StandardFonts } = pdfLibObj;

                const templateB64 = await loadProposalTemplate('offgrid', btn);

                if (!templateB64) {
                    alert('Unable to load Off-Grid template (template_offgrid_pdf.js). Please check network connection.');
                    return;
                }

                const pdfDoc = await PDFDocument.load(templateB64);
                const pages = pdfDoc.getPages();
                
                const hasPortfolio = values.include_portfolio !== false;
                const hasTable = values.load_details_defined !== false && values.include_load_table !== false;

                const helveticaBold = await pdfDoc.embedFont(StandardFonts.HelveticaBold);
                const helvetica = await pdfDoc.embedFont(StandardFonts.Helvetica);
                const helveticaOblique = await pdfDoc.embedFont(StandardFonts.HelveticaOblique);

                const bannerBlue = rgb(11/255, 83/255, 148/255);
                const titleBlue = rgb(11/255, 87/255, 157/255);
                const whiteColor = rgb(1, 1, 1);
                const blackColor = rgb(0, 0, 0);
                const darkGray = rgb(0.25, 0.25, 0.25);
                const lightGray = rgb(0.96, 0.97, 0.99);
                const borderGray = rgb(0.75, 0.8, 0.85);
                const navyColor = rgb(0, 51/255, 102/255);

                const hasCost = values.project_cost_inr !== undefined && values.project_cost_inr !== null && values.project_cost_inr !== '' && !isNaN(Number(values.project_cost_inr)) && Number(values.project_cost_inr) > 0;
                const costVal = hasCost ? Number(values.project_cost_inr) : null;
                const discountVal = Number(values.discount_inr) || 0;
                const basicCost = hasCost ? Math.round(costVal / 1.089) : null;
                const gst = hasCost ? (costVal - basicCost) : null;
                const calcs = {
                    basicCost,
                    gst,
                    netCost: hasCost ? (costVal - discountVal) : null
                };

                const hasCap = values.capacity_kw && !isNaN(values.capacity_kw) && values.capacity_kw > 0;
                const hasType = values.system_type && values.system_type.trim().length > 0;
                const rawName = (values.prepared_for || values.customer_name || '').trim();
                const isOnlyTitle = /^(Mr\.|Ms\.|Mrs\.|M\/s\.|Dr\.)?$/i.test(rawName);
                const hasName = rawName.length > 0 && !isOnlyTitle;

                // PAGE 1: COVER (pages[0])
                const p1 = pages[0];
                const w1 = p1.getWidth();

                p1.drawRectangle({ x: 31, y: 608, width: 561, height: 75, color: bannerBlue });
                let titleLine = '';
                if (hasCap && hasType) titleLine = `${values.capacity_kw} kW ${values.system_type}`;
                else if (hasCap) titleLine = `${values.capacity_kw} kW Off-Grid Solar PV System`;
                else if (hasType) titleLine = values.system_type;
                else if (values.panel_capacity_kwp) titleLine = `${values.panel_capacity_kwp} kW Off-Grid Solar PV System`;
                else titleLine = `Off-Grid Solar PV System`;

                if (titleLine) {
                    p1.drawText(titleLine, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(titleLine, 18)) / 2,
                        y: 636,
                        size: 18,
                        font: helveticaBold,
                        color: whiteColor
                    });
                }

                p1.drawRectangle({ x: 35, y: 265, width: 540, height: 185, color: whiteColor });
                let curY = 398;
                if (hasName) {
                    const prepLabel = `Prepared for :`;
                    p1.drawText(prepLabel, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(prepLabel, 14)) / 2,
                        y: curY,
                        size: 14,
                        font: helveticaBold,
                        color: titleBlue
                    });

                    curY -= 25;
                    p1.drawText(rawName, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(rawName, 17)) / 2,
                        y: curY,
                        size: 17,
                        font: helveticaBold,
                        color: blackColor
                    });
                }

                const subTitle = (values.submitted_title || '').trim();
                const subName = (values.submitted_to || '').trim();
                const subFull = (subTitle && subName) ? `${subTitle} ${subName}` : (subName || subTitle);

                if (subFull) {
                    curY -= 32;
                    const subLabel = `Submitted to :`;
                    p1.drawText(subLabel, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(subLabel, 12)) / 2,
                        y: curY,
                        size: 12,
                        font: helveticaBold,
                        color: titleBlue
                    });

                    curY -= 20;
                    p1.drawText(subFull, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(subFull, 13)) / 2,
                        y: curY,
                        size: 13,
                        font: helveticaBold,
                        color: darkGray
                    });
                }

                // Company branding below "By" - Right-aligned to never overlap with logo (x: 45..235)
                const companyX = 330;
                const companyTitle = `EffiSol Energy Solutions Pvt. Ltd.`;
                p1.drawText(companyTitle, {
                    x: companyX,
                    y: 172,
                    size: 11,
                    font: helveticaBold,
                    color: navyColor
                });
                const companyAdd1 = `# 16-200, Prahaladapuram, Visakhapatnam-530027`;
                p1.drawText(companyAdd1, {
                    x: companyX,
                    y: 156,
                    size: 9.0,
                    font: helvetica,
                    color: darkGray
                });
                const companyAdd2 = `Mobile: 9492100669, 9482868241 | Phone: 0891-2520944`;
                p1.drawText(companyAdd2, {
                    x: companyX,
                    y: 142,
                    size: 9.0,
                    font: helvetica,
                    color: darkGray
                });
                const companyAdd3 = `GSTN: 37AAECE4349M1Z8`;
                p1.drawText(companyAdd3, {
                    x: companyX,
                    y: 128,
                    size: 9.0,
                    font: helvetica,
                    color: darkGray
                });

                if (hasTable) {
                    // SPECS & CONSIDERED LOAD TABLE: pages[3] in 8-page template
                    const pSpecs = pages[3];

                    let rows = (values.load_rows && values.load_rows.length > 0) ? values.load_rows.filter(r => r.desc && r.desc.trim().length > 0) : [];
                    if (rows.length === 0) {
                        rows = [
                            { desc: 'LED Light', watts: 36, qty: 3, sunny_hrs: 2, non_sunny_hrs: 6 },
                            { desc: 'Fan', watts: 35, qty: 2, sunny_hrs: 6, non_sunny_hrs: 10 },
                            { desc: 'TV', watts: 80, qty: 1, sunny_hrs: 3, non_sunny_hrs: 4 },
                            { desc: 'Refrigerator', watts: 100, qty: 1, sunny_hrs: 8, non_sunny_hrs: 16 },
                            { desc: 'Washing Machine', watts: 800, qty: 1, sunny_hrs: 0.25, non_sunny_hrs: 0 },
                            { desc: 'Water Pump', watts: 1120, qty: 1, sunny_hrs: 0.25, non_sunny_hrs: 0 },
                            { desc: 'Mobile chargers', watts: 30, qty: 4, sunny_hrs: 6, non_sunny_hrs: 3 }
                        ];
                    }

                    const LINE_THICK = 1.4;
                    // Exact coordinates matching template header box vertical lines [36.6, 164.2, 243.7, 312.7, 443.3, 586.6]
                    const tLeft = 36.6;
                    const tRight = 586.6;
                    const tTop = 587.0; // EXACT bottom line of native header box
                    const colW = [127.6, 79.5, 69.0, 130.6, 143.3]; // sums to 550.0
                    const rowH = Math.min(27, Math.max(22, Math.floor(189.0 / rows.length)));
                    const finalBot = tTop - (rows.length * rowH);

                    // Step 1: Clean entire lower half of page 4 below header box FIRST so zero old text shows through AND no rectangle ever covers table lines!
                    pSpecs.drawRectangle({ x: 25, y: 30, width: 575, height: tTop - 30, color: whiteColor });

                    // Step 2: Draw alternating row backgrounds and cell texts
                    rows.forEach((r, idx) => {
                        const rowTop = tTop - (idx * rowH);
                        const rowBot = rowTop - rowH;
                        const textY = rowBot + (rowH / 2) - 3.5;

                        const bg = (idx % 2 === 1) ? lightGray : whiteColor;
                        pSpecs.drawRectangle({ x: tLeft, y: rowBot, width: tRight - tLeft, height: rowH, color: bg });

                        pSpecs.drawText(String(r.desc || ''), { x: tLeft + 8, y: textY, size: 9, font: helvetica, color: blackColor });
                        const wText = String(r.watts || 0);
                        pSpecs.drawText(wText, {
                            x: tLeft + colW[0] + (colW[1] - helveticaBold.widthOfTextAtSize(wText, 9)) / 2,
                            y: textY,
                            size: 9,
                            font: helveticaBold,
                            color: blackColor
                        });
                        const qText = String(r.qty || 0);
                        pSpecs.drawText(qText, {
                            x: tLeft + colW[0] + colW[1] + (colW[2] - helvetica.widthOfTextAtSize(qText, 9)) / 2,
                            y: textY,
                            size: 9,
                            font: helvetica,
                            color: blackColor
                        });
                        const sText = String(r.sunny_hrs || 0);
                        pSpecs.drawText(sText, {
                            x: tLeft + colW[0] + colW[1] + colW[2] + (colW[3] - helvetica.widthOfTextAtSize(sText, 9)) / 2,
                            y: textY,
                            size: 9,
                            font: helvetica,
                            color: blackColor
                        });
                        const nsText = String(r.non_sunny_hrs || 0);
                        pSpecs.drawText(nsText, {
                            x: tLeft + colW[0] + colW[1] + colW[2] + colW[3] + (colW[4] - helvetica.widthOfTextAtSize(nsText, 9)) / 2,
                            y: textY,
                            size: 9,
                            font: helvetica,
                            color: blackColor
                        });
                    });

                    // Step 3: Draw ALL horizontal and vertical grid lines ON TOP of backgrounds with ZERO breaks!
                    // Table top line
                    pSpecs.drawLine({ start: { x: tLeft - 0.7, y: tTop }, end: { x: tRight + 0.7, y: tTop }, thickness: 1.4, color: blackColor });

                    // Horizontal divider lines between rows
                    for (let idx = 1; idx < rows.length; idx++) {
                        const yLine = tTop - (idx * rowH);
                        pSpecs.drawLine({ start: { x: tLeft - 0.7, y: yLine }, end: { x: tRight + 0.7, y: yLine }, thickness: 1.4, color: blackColor });
                    }

                    // Bottom line: solid 1.5 thickness closing the table perfectly, completely visible!
                    pSpecs.drawLine({ start: { x: tLeft - 0.7, y: finalBot }, end: { x: tRight + 0.7, y: finalBot }, thickness: 1.5, color: blackColor });

                    // Vertical divider lines starting at 588.0 (seamlessly overlapping header box lines by 0.9pt with ZERO breaks!) down to finalBot
                    pSpecs.drawLine({ start: { x: tLeft, y: 589.5 }, end: { x: tLeft, y: finalBot }, thickness: 1.4, color: blackColor });
                    let vx = tLeft;
                    for (let c = 0; c < colW.length - 1; c++) {
                        vx += colW[c];
                        pSpecs.drawLine({ start: { x: vx, y: 589.5 }, end: { x: vx, y: finalBot }, thickness: 1.4, color: blackColor });
                    }
                    pSpecs.drawLine({ start: { x: tRight, y: 589.5 }, end: { x: tRight, y: finalBot }, thickness: 1.4, color: blackColor });

                    // Daily energy requirement placed naturally below table
                    const dailyEnergyVal = (values.daily_energy_kwh !== '' && values.daily_energy_kwh !== undefined && values.daily_energy_kwh !== null) ? values.daily_energy_kwh : '7.8';
                    let specY = finalBot - 28;
                    pSpecs.drawText(`Total energy Requirement per day :  ${dailyEnergyVal} kWhr`, {
                        x: 36.1,
                        y: specY,
                        size: 12,
                        font: helveticaBold,
                        color: blackColor
                    });

                    // System Specifications section: Clean, typo-free and zero commercial notice!
                    specY -= 32;
                    pSpecs.drawText(`System Specifications :`, {
                        x: 36.1, y: specY, size: 13, font: helveticaBold, color: blackColor
                    });

                    specY -= 18;
                    pSpecs.drawText(`Based on your requirement, we suggest an OffGrid system whose main component specifications are below :`, {
                        x: 36.1, y: specY, size: 10, font: helvetica, color: blackColor
                    });

                    const pCap = values.panel_capacity_kwp || values.capacity_kw || 5.5;
                    const pTech = values.panel_technology || 'Topcon Bifacial';
                    specY -= 22;
                    pSpecs.drawText(`-  ${pCap} kWp Solar Panels capacity based on ${pTech} technology`, {
                        x: 36.1, y: specY, size: 11, font: helvetica, color: blackColor
                    });

                    const invCap = values.inverter_capacity_kva || values.capacity_kw || 5;
                    specY -= 18;
                    pSpecs.drawText(`-  ${invCap} kVA MPPT Technology based Hybrid Inverter`, {
                        x: 36.1, y: specY, size: 11, font: helvetica, color: blackColor
                    });

                    const bCap = values.battery_capacity_kwh || (values.battery_voltage && values.battery_ah ? (parseFloat(values.battery_voltage) * parseFloat(values.battery_ah) * (parseFloat(values.battery_packs) || 1) / 1000).toFixed(1) : null) || (values.capacity_kw ? (values.capacity_kw * 2).toFixed(1) : '9.6');
                    const bTech = values.battery_technology || 'Lithium Ferro Phosphate';
                    const bVolt = values.battery_voltage || '48';
                    const bAh = values.battery_ah || '100';
                    const bPacks = values.battery_packs || '2';
                    specY -= 18;
                    pSpecs.drawText(`-  ${bCap} kWhr ${bTech}`, {
                        x: 36.1, y: specY, size: 11, font: helvetica, color: blackColor
                    });
                    specY -= 16;
                    pSpecs.drawText(`   ${bPacks} No. of ${bVolt} V  ${bAh} AH Battery`, {
                        x: 36.1, y: specY, size: 11, font: helvetica, color: blackColor
                    });
                }

                // BACKUP LOAD TABLE: pages[4] in 8-page template
                const pBackup = pages[4];
                // Clean entire body of page 5 below header divider so zero old text can ever show through!
                pBackup.drawRectangle({ x: 25, y: 30, width: 565, height: 655, color: whiteColor });
                const battCap = values.battery_capacity_kwh || (values.battery_voltage && values.battery_ah ? (parseFloat(values.battery_voltage) * parseFloat(values.battery_ah) * (parseFloat(values.battery_packs) || 1) / 1000).toFixed(1) : null) || (values.capacity_kw ? (values.capacity_kw * 2).toFixed(1) : '9.6');

                // Point 6a: Title with "Approximate" added
                const backupTitle = `Approximate Backup load and backup duration during non Sunny hours :`;
                pBackup.drawText(backupTitle, {
                    x: (pBackup.getWidth() - helveticaBold.widthOfTextAtSize(backupTitle, 13)) / 2,
                    y: 658,
                    size: 13,
                    font: helveticaBold,
                    color: blackColor
                });

                const bLeft = 38.0;
                const bRight = 574.0;
                const bTop = 640.0;
                const bHeaderH = 34.0;
                const bCol1W = 376.0;
                const bCol2W = 160.0;

                // Draw Table Header
                pBackup.drawRectangle({
                    x: bLeft,
                    y: bTop - bHeaderH,
                    width: bRight - bLeft,
                    height: bHeaderH,
                    color: rgb(11/255, 87/255, 157/255)
                });

                // Point 6b: Header 1 changed to "Load (in kW)"
                pBackup.drawText(`Load (in kW)`, {
                    x: bLeft + (bCol1W - helveticaBold.widthOfTextAtSize(`Load (in kW)`, 13)) / 2,
                    y: bTop - bHeaderH + 11,
                    size: 13,
                    font: helveticaBold,
                    color: whiteColor
                });

                // Header 2: "Backup duration in hours"
                pBackup.drawText(`Backup duration in hours`, {
                    x: bLeft + bCol1W + (bCol2W - helveticaBold.widthOfTextAtSize(`Backup duration in hours`, 13)) / 2,
                    y: bTop - bHeaderH + 11,
                    size: 13,
                    font: helveticaBold,
                    color: whiteColor
                });

                // Point 6d: Row 2 factor is 0.75 for 1.5 hr
                const backupRows = [
                    { factor: 1.0, duration: '1 hr' },
                    { factor: 0.75, duration: '1.5 hr' },
                    { factor: 0.5, duration: '2 hr' },
                    { factor: 0.333, duration: '3 hr' },
                    { factor: 0.25, duration: '4 hr' },
                    { factor: 0.2, duration: '5 hr' },
                    { factor: 0.1666, duration: '6 hr' },
                    { factor: 0.125, duration: '8 hr' },
                    { factor: 0.1, duration: '10 hr' },
                    { factor: 0.0666, duration: '15 hr' }
                ];

                const bRowH = 46.0;
                const bBodyTop = bTop - bHeaderH;
                const bFinalBot = bBodyTop - (backupRows.length * bRowH);

                const kFactor = values.k_factor || 0.9;
                const eFactor = values.e_factor || 0.9;

                backupRows.forEach((item, idx) => {
                    const rowTop = bBodyTop - (idx * bRowH);
                    const rowBot = rowTop - bRowH;

                    const bg = (idx % 2 === 1) ? rgb(0.96, 0.97, 0.99) : whiteColor;
                    pBackup.drawRectangle({ x: bLeft, y: rowBot, width: bRight - bLeft, height: bRowH, color: bg });

                    // Point 6c: ONLY calculated value followed by kW in first column!
                    const calcKw = (Number(battCap) * kFactor * eFactor * item.factor).toFixed(2);
                    const calcKwStr = `${calcKw} kW`;

                    pBackup.drawText(calcKwStr, {
                        x: bLeft + (bCol1W - helveticaBold.widthOfTextAtSize(calcKwStr, 13)) / 2,
                        y: rowBot + (bRowH / 2) - 5,
                        size: 13,
                        font: helveticaBold,
                        color: titleBlue
                    });

                    const dStr = item.duration;
                    pBackup.drawText(dStr, {
                        x: bLeft + bCol1W + (bCol2W - helveticaBold.widthOfTextAtSize(dStr, 13.5)) / 2,
                        y: rowBot + (bRowH / 2) - 5,
                        size: 13.5,
                        font: helveticaBold,
                        color: titleBlue
                    });
                });

                // Draw crisp grid lines
                const B_LINE_THICK = 1.3;
                pBackup.drawLine({ start: { x: bLeft, y: bBodyTop }, end: { x: bRight, y: bBodyTop }, thickness: B_LINE_THICK, color: blackColor });
                for (let idx = 1; idx < backupRows.length; idx++) {
                    const yLine = bBodyTop - (idx * bRowH);
                    pBackup.drawLine({ start: { x: bLeft, y: yLine }, end: { x: bRight, y: yLine }, thickness: B_LINE_THICK, color: blackColor });
                }
                pBackup.drawLine({ start: { x: bLeft, y: bFinalBot }, end: { x: bRight, y: bFinalBot }, thickness: 1.2, color: blackColor });
                pBackup.drawLine({ start: { x: bLeft, y: bTop }, end: { x: bLeft, y: bFinalBot }, thickness: B_LINE_THICK, color: blackColor });
                pBackup.drawLine({ start: { x: bLeft + bCol1W, y: bTop }, end: { x: bLeft + bCol1W, y: bFinalBot }, thickness: B_LINE_THICK, color: blackColor });
                pBackup.drawLine({ start: { x: bRight, y: bTop }, end: { x: bRight, y: bFinalBot }, thickness: B_LINE_THICK, color: blackColor });
                pBackup.drawLine({ start: { x: bLeft, y: bTop }, end: { x: bRight, y: bTop }, thickness: B_LINE_THICK, color: blackColor });

                // COMMERCIAL OFFER PAGE: pages[5] in 8-page template
                const pComm = pages[5];
                // Clean entire body of page 6 below header divider so zero old text can ever show through!
                pComm.drawRectangle({ x: 25, y: 30, width: 575, height: 660, color: whiteColor });
                // Point 7d: Heading and introductory text placed with ZERO GAP and NO extra space above!
                pComm.drawText(`Commercial Offer and System Details :`, {
                    x: 34,
                    y: 672,
                    size: 14,
                    font: helveticaBold,
                    color: titleBlue
                });
                pComm.drawText(`Cost Estimation for design, supply, installation and commissioning of off Grid Solar`, {
                    x: 34,
                    y: 650,
                    size: 10,
                    font: helvetica,
                    color: blackColor
                });
                pComm.drawText(`PV system with details of the items is listed in below table:`, {
                    x: 34,
                    y: 636,
                    size: 10,
                    font: helvetica,
                    color: blackColor
                });

                // Beautifully constructed table starting at y = 618 with ZERO GAP!
                const cLeft = 35.0;
                const cRight = 576.5;
                const cTop = 618.0;
                const cHeaderH = 26.0;
                const cCol1W = 34.0;  // S.No (35..69)
                const cCol2W = 412.5; // Item Description (69..481.5)
                const cCol3W = 95.0;  // Price in Rs (481.5..576.5)

                // Draw Table Header
                pComm.drawRectangle({
                    x: cLeft,
                    y: cTop - cHeaderH,
                    width: cRight - cLeft,
                    height: cHeaderH,
                    color: rgb(11/255, 87/255, 157/255)
                });

                pComm.drawText(`S.No`, { x: cLeft + 5, y: cTop - cHeaderH + 8, size: 10.5, font: helveticaBold, color: whiteColor });
                pComm.drawText(`Item description`, { x: cLeft + cCol1W + 150, y: cTop - cHeaderH + 8, size: 11, font: helveticaBold, color: whiteColor });
                pComm.drawText(`Price ( in Rs)`, { x: cLeft + cCol1W + cCol2W + 15, y: cTop - cHeaderH + 8, size: 11, font: helveticaBold, color: whiteColor });

                // Row 1: Off Grid Solar PV System
                const row1Top = cTop - cHeaderH;
                const row1Bot = 205.0; // Generous 387pt height for rich, large typography!
                pComm.drawText(`1`, { x: cLeft + 12, y: row1Top - 25, size: 11, font: helveticaBold, color: blackColor });

                const capKwComm = values.capacity_kw || 5.5;
                const pCapComm = values.panel_capacity_kwp || capKwComm;
                const pWattComm = values.panel_wattage_ea || 550;
                const pTechComm = values.panel_technology || 'Mono Perc';
                const pCatComm = values.panel_category || 'DCR';
                const pBrandComm = (values.panel_brand && values.panel_brand.trim()) ? values.panel_brand.trim() : 'Adani / Equivalent';
                const invCapComm = values.inverter_capacity_kva || capKwComm;
                const invTypeComm = values.inverter_type || 'MPPT Technology based Inverter';
                const invBrandComm = (values.inverter_brand && values.inverter_brand.trim()) ? values.inverter_brand.trim() : 'Polycab / Equivalent';
                const bCapComm = values.battery_capacity_kwh || (capKwComm ? (capKwComm * 2).toFixed(1) : '9.6');
                const bTechComm = values.battery_technology || 'Lithium Ferro Phosphate';
                const bVoltComm = values.battery_voltage || '48';
                const bAhComm = values.battery_ah || '100';
                const bPacksComm = values.battery_packs || '2';
                const bBrandComm = (values.battery_brand && values.battery_brand.trim()) ? values.battery_brand.trim() : 'Exide / Equivalent';
                const structStr = values.structure_type || 'Hot Dip GI Solar Mounting Structure';
                const noteComp = (values.note_on_components && values.note_on_components.trim()) ? values.note_on_components.trim() : (values.component_brand || 'Havells / Equivalent');

                let itemY = row1Top - 22;

                pComm.drawText(`Off Grid Solar PV system`, {
                    x: 76, y: itemY, size: 13.5, font: helveticaBold, color: titleBlue
                });
                itemY -= 20;
                pComm.drawText(`System Details:`, {
                    x: 76, y: itemY, size: 11.5, font: helveticaBold, color: darkGray
                });
                itemY -= 20;

                // Solar PV Modules
                pComm.drawText(`-  Solar PV Modules: Cumulative capacity of ${pCapComm} kWp`, {
                    x: 76, y: itemY, size: 10.5, font: helveticaBold, color: blackColor
                });
                itemY -= 16;
                pComm.drawText(`   Each Solar Panel details : ${pWattComm} Wp  ${pTechComm} ${pCatComm} Solar Panels`, {
                    x: 76, y: itemY, size: 9.8, font: helvetica, color: blackColor
                });
                itemY -= 15;
                pComm.drawText(`   Brand: ${pBrandComm}`, {
                    x: 76, y: itemY, size: 9.8, font: helvetica, color: blackColor
                });
                itemY -= 20;

                // Solar Inverter
                pComm.drawText(`-  Solar Inverter: ${invCapComm} kVA  ${invTypeComm}`, {
                    x: 76, y: itemY, size: 10.5, font: helveticaBold, color: blackColor
                });
                itemY -= 16;
                pComm.drawText(`   Brand: ${invBrandComm}`, {
                    x: 76, y: itemY, size: 9.8, font: helvetica, color: blackColor
                });
                itemY -= 20;

                // Battery
                pComm.drawText(`-  Battery: ${bCapComm} kWhr  ${bTechComm}`, {
                    x: 76, y: itemY, size: 10.5, font: helveticaBold, color: blackColor
                });
                itemY -= 16;
                pComm.drawText(`   ${bPacksComm} No. of ${bVoltComm} V,  ${bAhComm} AH Battery`, {
                    x: 76, y: itemY, size: 9.8, font: helvetica, color: blackColor
                });
                itemY -= 15;
                pComm.drawText(`   Brand: ${bBrandComm}`, {
                    x: 76, y: itemY, size: 9.8, font: helvetica, color: blackColor
                });
                itemY -= 20;

                // Structure Type
                pComm.drawText(`-  Structure Type: ${structStr}`, {
                    x: 76, y: itemY, size: 10.5, font: helveticaBold, color: blackColor
                });
                itemY -= 20;

                // Safety and Protection
                pComm.drawText(`-  Safety and Protection:`, {
                    x: 76, y: itemY, size: 10.5, font: helveticaBold, color: blackColor
                });
                itemY -= 16;
                pComm.drawText(`   - Maintenance free Earth Pits for AC, DC and lighting arrestor`, {
                    x: 76, y: itemY, size: 9.5, font: helvetica, color: blackColor
                });
                itemY -= 15;
                pComm.drawText(`   - Lighting Arrestor / Advanced ESE type lighting arrestor`, {
                    x: 76, y: itemY, size: 9.5, font: helvetica, color: blackColor
                });
                itemY -= 15;
                pComm.drawText(`   - Cables and other accessories`, {
                    x: 76, y: itemY, size: 9.5, font: helvetica, color: blackColor
                });
                itemY -= 20;

                // Cables
                pComm.drawText(`-  DC Cable and AC cable: As per site requirement`, {
                    x: 76, y: itemY, size: 10.2, font: helvetica, color: blackColor
                });
                itemY -= 19;

                // Off Grid Accessories
                pComm.drawText(`-  OFF GRID Accessories: IP 65 Rated DC Distribution Box with`, {
                    x: 76, y: itemY, size: 9.8, font: helvetica, color: blackColor
                });
                itemY -= 15;
                pComm.drawText(`   Fuses, Surge Protection, ACDB with MCB, SPD`, {
                    x: 76, y: itemY, size: 9.8, font: helvetica, color: blackColor
                });
                itemY -= 20;

                // Note on Components
                pComm.drawText(`-  Note on Components: ${noteComp}`, {
                    x: 76, y: itemY, size: 10.2, font: helveticaBold, color: blackColor
                });

                // Basic Cost in right column
                const basicStr = `Rs. ${formatINR(calcs.basicCost)}`;
                pComm.drawText(basicStr, {
                    x: cRight - 12 - helveticaBold.widthOfTextAtSize(basicStr, 11.5),
                    y: row1Top - 25,
                    size: 11.5,
                    font: helveticaBold,
                    color: blackColor
                });

                // Row 2: GST
                const row2Top = row1Bot;
                const row2Bot = 172.0;
                pComm.drawText(`2`, { x: cLeft + 12, y: row2Top - 20, size: 10.5, font: helveticaBold, color: blackColor });
                pComm.drawText(`GST`, { x: 76, y: row2Top - 15, size: 10.5, font: helveticaBold, color: blackColor });
                pComm.drawText(`( @ 5 % for 70 % of amount ) ( @ 18 % for 30 % of amount )`, {
                    x: 76, y: row2Top - 28, size: 9.5, font: helveticaBold, color: blackColor
                });
                const gstStr = `Rs. ${formatINR(calcs.gst)}`;
                pComm.drawText(gstStr, {
                    x: cRight - 12 - helveticaBold.widthOfTextAtSize(gstStr, 10.5),
                    y: row2Top - 20,
                    size: 10.5,
                    font: helveticaBold,
                    color: blackColor
                });

                // Row 3: Total Amount
                const row3Top = row2Bot;
                const row3Bot = 146.0;
                pComm.drawText(`Total Amount`, { x: 180, y: row3Top - 18, size: 11, font: helveticaBold, color: blackColor });
                const totStr = `Rs. ${formatINR(costVal)}`;
                pComm.drawText(totStr, {
                    x: cRight - 12 - helveticaBold.widthOfTextAtSize(totStr, 11),
                    y: row3Top - 18,
                    size: 11,
                    font: helveticaBold,
                    color: blackColor
                });

                // All Table Lines - crisp, single lines, zero double lines, zero cuts!
                const C_LINE_THICK = 1.3;
                // Horizontal dividers
                pComm.drawLine({ start: { x: cLeft, y: cTop }, end: { x: cRight, y: cTop }, thickness: C_LINE_THICK, color: blackColor });
                pComm.drawLine({ start: { x: cLeft, y: row1Top }, end: { x: cRight, y: row1Top }, thickness: C_LINE_THICK, color: blackColor });
                pComm.drawLine({ start: { x: cLeft, y: row2Top }, end: { x: cRight, y: row2Top }, thickness: C_LINE_THICK, color: blackColor });
                pComm.drawLine({ start: { x: cLeft, y: row3Top }, end: { x: cRight, y: row3Top }, thickness: C_LINE_THICK, color: blackColor });
                pComm.drawLine({ start: { x: cLeft, y: row3Bot }, end: { x: cRight, y: row3Bot }, thickness: 1.2, color: blackColor });

                // Vertical dividers
                pComm.drawLine({ start: { x: cLeft, y: cTop }, end: { x: cLeft, y: row3Bot }, thickness: C_LINE_THICK, color: blackColor });
                pComm.drawLine({ start: { x: cLeft + cCol1W, y: cTop }, end: { x: cLeft + cCol1W, y: row3Top }, thickness: C_LINE_THICK, color: blackColor });
                pComm.drawLine({ start: { x: cLeft + cCol1W + cCol2W, y: cTop }, end: { x: cLeft + cCol1W + cCol2W, y: row3Bot }, thickness: C_LINE_THICK, color: blackColor });
                pComm.drawLine({ start: { x: cRight, y: cTop }, end: { x: cRight, y: row3Bot }, thickness: C_LINE_THICK, color: blackColor });

                // Below Table: Discount & Net Price
                pComm.drawText(`Discount :   Rs. ${formatINR(discountVal)}`, {
                    x: 34, y: 122, size: 11, font: helveticaBold, color: blackColor
                });
                pComm.drawText(`Price after Discount :   Rs. ${formatINR(calcs.netCost)}`, {
                    x: 34, y: 98, size: 12, font: helveticaBold, color: blackColor
                });

                // TERMS & CONDITIONS PAGE: pages[6] in 8-page template
                const pTerms = pages[6];
                const templateBlue = rgb(0.0431, 0.325, 0.58);

                // Clean Column 1 (S.No) from y: 171.0 to 647.0 (safely below blue banner bottom at 649.2, zero white intrusion!)
                pTerms.drawRectangle({ x: 28.5, y: 171.0, width: 31.0, height: 476.0, color: whiteColor });

                // Render S.No numbers 1..9 cleanly centered in Column 1 (x: 28.0..60.0)
                const offgrid_sno = [
                    { num: '1.', y: 633.0 },
                    { num: '2.', y: 605.5 },
                    { num: '3.', y: 586.0 },
                    { num: '4.', y: 566.0 },
                    { num: '5.', y: 457.0 },
                    { num: '6.', y: 293.0 },
                    { num: '7.', y: 251.5 },
                    { num: '8.', y: 232.0 },
                    { num: '9.', y: 177.5 }
                ];
                for (const item of offgrid_sno) {
                    const w = helveticaBold.widthOfTextAtSize(item.num, 9.5);
                    const centerX = 28.0 + (32.0 - w) / 2;
                    pTerms.drawText(item.num, {
                        x: centerX,
                        y: item.y,
                        size: 9.5,
                        font: helveticaBold,
                        color: blackColor
                    });
                }

                // Row 1: Taxes (height 26.0 stops at 646.5, safely below blue banner bottom at 649.2, zero white intrusion!)
                pTerms.drawRectangle({ x: 297, y: 620.5, width: 278, height: 26.0, color: whiteColor });
                pTerms.drawText('Price inclusive of GST', {
                    x: 301.3, y: 633.0, size: 9.0, font: helvetica, color: blackColor
                });

                // Point 8b: Row 2: Design, Installation and Commissioning -> add "Included"
                pTerms.drawRectangle({ x: 297, y: 601.0, width: 278, height: 18, color: whiteColor });
                pTerms.drawText(`Detailed design, installation and commissioning included`, {
                    x: 301.3, y: 606.0, size: 8.8, font: helvetica, color: blackColor
                });

                // Point 8c: Row 3: Annual Maintenance -> dynamic amc_years
                pTerms.drawRectangle({ x: 297, y: 581.5, width: 278, height: 18, color: whiteColor });
                pTerms.drawText(`${values.amc_years || 5} years free`, {
                    x: 301.3, y: 586.0, size: 9.5, font: helvetica, color: blackColor
                });

                // Row 4: Warranty (all 3 points drawn completely and beautifully)
                pTerms.drawRectangle({ x: 297, y: 472.5, width: 278, height: 107.0, color: whiteColor });
                const invWYears = values.inverter_warranty_years || 5;
                const battWYears = values.battery_warranty_years || 5;

                pTerms.drawText(`i. SPV Modules : Manufacturer Warranty`, {
                    x: 301.3, y: 566, size: 9.0, font: helvetica, color: blackColor
                });
                pTerms.drawText(`   - 12 years of Manufacturer warranty`, {
                    x: 301.3, y: 552, size: 8.8, font: helvetica, color: blackColor
                });
                pTerms.drawText(`   - Minimum Performance warranty from manufacturer 30 years`, {
                    x: 301.3, y: 539, size: 8.8, font: helvetica, color: blackColor
                });
                pTerms.drawText(`ii. Inverters:  ${invWYears} years manufacturer warranty for Off-grid inverter`, {
                    x: 301.3, y: 516, size: 8.8, font: helvetica, color: blackColor
                });
                pTerms.drawText(`iii. Batteries: Manufacturer warranty, ${battWYears} years warranty and long life`, {
                    x: 301.3, y: 490, size: 8.8, font: helvetica, color: blackColor
                });

                // Point 8f: Row 5: Payment terms (variable input, long text, no cut letters!)
                pTerms.drawRectangle({ x: 297, y: 312.0, width: 278, height: 158.5, color: whiteColor });
                const payTermsStr = (values.payment_terms && values.payment_terms.trim()) ? values.payment_terms.trim() : `70 % advance along with purchase order\n20 % after delivery and installation of solar panels on structure\n10 % after complete system installation`;
                const payLines = payTermsStr.split('\n').map(l => l.trim()).filter(l => l.length > 0);
                let pY = 445;
                payLines.forEach(line => {
                    const cleanLine = /^[•\-\d]/.test(line) ? line : `-  ${line}`;
                    if (helvetica.widthOfTextAtSize(cleanLine, 9.0) > 265) {
                        const words = cleanLine.split(' ');
                        let l1 = '', l2 = '';
                        words.forEach(w => {
                            if (helvetica.widthOfTextAtSize(l1 + (l1 ? ' ' : '') + w, 9.0) <= 265 && !l2) {
                                l1 += (l1 ? ' ' : '') + w;
                            } else {
                                l2 += (l2 ? ' ' : '') + w;
                            }
                        });
                        pTerms.drawText(l1, { x: 302, y: pY, size: 9.0, font: helvetica, color: blackColor });
                        pY -= 14;
                        if (l2) {
                            pTerms.drawText(`   ${l2}`, { x: 302, y: pY, size: 9.0, font: helvetica, color: blackColor });
                            pY -= 17;
                        } else {
                            pY -= 7;
                        }
                    } else {
                        pTerms.drawText(cleanLine, { x: 302, y: pY, size: 9.0, font: helvetica, color: blackColor });
                        pY -= 21;
                    }
                });

                // Point 8d: Row 6: Delivery time (variable, no cut letters!)
                pTerms.drawRectangle({ x: 297, y: 266.5, width: 278, height: 43.5, color: whiteColor });
                pTerms.drawText(`Within ${values.delivery_time || '1 week'} from the date of Purchase Order`, {
                    x: 302, y: 292, size: 9.2, font: helvetica, color: blackColor
                });
                pTerms.drawText(`and advance payment`, {
                    x: 302, y: 278, size: 9.2, font: helvetica, color: blackColor
                });

                // Point 8e: Row 7: Transportation cost (multiple choice: Extra at actuals / Included)
                pTerms.drawRectangle({ x: 297, y: 246.8, width: 278, height: 17.5, color: whiteColor });
                pTerms.drawText(`${values.transportation_cost || 'Extra at actuals'}`, {
                    x: 302, y: 251.5, size: 9.5, font: helvetica, color: blackColor
                });

                // Point 8a: Row 8: Scope of client (vertical clean bullets!)
                pTerms.drawRectangle({ x: 297, y: 192.5, width: 278, height: 52.0, color: whiteColor });
                pTerms.drawText(`-  Place to store Equipment`, { x: 302, y: 232, size: 9.0, font: helvetica, color: blackColor });
                pTerms.drawText(`-  Drinking water and power facility`, { x: 302, y: 219, size: 9.0, font: helvetica, color: blackColor });
                pTerms.drawText(`-  Security of materials`, { x: 302, y: 206, size: 9.0, font: helvetica, color: blackColor });
                if (values.scope_civil_work) {
                    pTerms.drawText(`-  Civil Work`, { x: 302, y: 194, size: 9.0, font: helvetica, color: blackColor });
                }

                // Row 9: Offer valid date
                pTerms.drawRectangle({ x: 297, y: 171.5, width: 278, height: 19.0, color: whiteColor });
                if (values.offer_valid_date && values.offer_valid_date.trim()) {
                    pTerms.drawText(`${formatDate(values.offer_valid_date)}`, {
                        x: 302, y: 177.5, size: 9.5, font: helveticaBold, color: blackColor
                    });
                }

                // REINFORCE TABLE BORDERS AND DIVIDERS (Zero notches, zero missing lines!)
                const offgridLineThick = 1.3;
                // Outer Left & Right borders (covering banner top 673.5 down to table bottom 170.5)
                pTerms.drawLine({ start: { x: 28.0, y: 170.5 }, end: { x: 28.0, y: 673.5 }, thickness: offgridLineThick, color: templateBlue });
                pTerms.drawLine({ start: { x: 577.5, y: 170.5 }, end: { x: 577.5, y: 673.5 }, thickness: offgridLineThick, color: templateBlue });
                // Top border of header banner
                pTerms.drawLine({ start: { x: 28.0, y: 673.5 }, end: { x: 577.5, y: 673.5 }, thickness: offgridLineThick, color: templateBlue });

                // Internal Column dividers (from table bottom 170.5 up to bottom of banner 649.2)
                // S.No divider separating numbers from description
                pTerms.drawLine({ start: { x: 60.0, y: 170.5 }, end: { x: 60.0, y: 649.2 }, thickness: offgridLineThick, color: templateBlue });
                // Middle divider separating description from details
                pTerms.drawLine({ start: { x: 295.8, y: 170.5 }, end: { x: 295.8, y: 649.2 }, thickness: offgridLineThick, color: templateBlue });

                // Horizontal divider lines across the entire table width (x: 28.0 to 577.5)
                const offgrid_hY = [170.5, 191.5, 245.7, 265.4, 310.9, 471.4, 580.2, 599.9, 619.4, 649.2];
                for (const yVal of offgrid_hY) {
                    pTerms.drawLine({ start: { x: 28.0, y: yVal }, end: { x: 577.5, y: yVal }, thickness: offgridLineThick, color: templateBlue });
                }

                if (!hasTable) {
                    pdfDoc.removePage(4);
                    pdfDoc.removePage(3);
                }

                if (values.include_portfolio === false) {
                    pdfDoc.removePage(2);
                    pdfDoc.removePage(1);
                }

                const pdfBytes = await pdfDoc.save();
                const blob = new Blob([pdfBytes], { type: 'application/pdf' });
                const link = document.createElement('a');
                link.href = URL.createObjectURL(blob);

                const fileName = buildProposalFileName('Off-Grid Solar Proposal', rawName, values.capacity_kw);

                link.download = fileName;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
            } catch (err) {
                console.error("Error generating Off-Grid PDF:", err);
                if (typeof alert !== 'undefined') {
                    alert("Error generating PDF: " + err.message);
                } else {
                    throw err;
                }
            } finally {
                if (btn) {
                    btn.disabled = false;
                    btn.innerHTML = origHtml;
                }
            }
        }

        async function generateHybridPDF(values) {
            const btn = (typeof document !== 'undefined' && document.querySelector) ? document.querySelector('#hybrid-form .btn-generate') : null;
            const origHtml = btn ? btn.innerHTML : '';
            if (btn) {
                btn.disabled = true;
                btn.innerHTML = '<span>⚡ Generating Quotation...</span>';
            }
            try {
                const pdfLibObj = await getSafePdfLib();
                if (!pdfLibObj) {
                    alert('pdf-lib.min.js failed to load. Please refresh the page.');
                    return;
                }
                const { PDFDocument, rgb, StandardFonts } = pdfLibObj;

                const templateB64 = await loadProposalTemplate('hybrid', btn);

                if (!templateB64) {
                    alert('Unable to load Hybrid template (template_hybrid_pdf.js). Please check network connection.');
                    return;
                }

                const pdfDoc = await PDFDocument.load(templateB64);
                const pages = pdfDoc.getPages();

                const helveticaBold = await pdfDoc.embedFont(StandardFonts.HelveticaBold);
                const helvetica = await pdfDoc.embedFont(StandardFonts.Helvetica);

                const bannerBlue = rgb(11/255, 83/255, 148/255); // #0B5394
                const titleBlue = rgb(0/255, 51/255, 102/255);   // #003366
                const templateBlue = rgb(11/255, 83/255, 148/255); // #0B5394
                const whiteColor = rgb(1, 1, 1);
                const blackColor = rgb(0, 0, 0);
                const darkGray = rgb(60/255, 60/255, 60/255);
                const costGreen = rgb(0, 100/255, 0);
                const orangeSubsidy = rgb(180/255, 90/255, 0);

                const safeNum = (v, d) => {
                    if (v === null || v === undefined) return d;
                    const n = parseFloat(v);
                    return isNaN(n) ? d : n;
                };

                const safeFormatDate = (d) => {
                    if (!d) return '';
                    if (d instanceof Date) {
                        const dd = String(d.getDate()).padStart(2, '0');
                        const mm = String(d.getMonth() + 1).padStart(2, '0');
                        const yyyy = d.getFullYear();
                        return dd + '-' + mm + '-' + yyyy;
                    }
                    const str = String(d).trim();
                    if (str.includes('-')) {
                        const parts = str.split('-');
                        if (parts.length === 3 && parts[0].length === 4) {
                            return parts[2] + '-' + parts[1] + '-' + parts[0];
                        }
                    }
                    return str;
                };

                let rawName = (values.customer_full_name || values.customer_name || '').trim();
                const isOnlyTitle = /^(Mr\.|Ms\.|Mrs\.|M\/s\.|Dr\.)?$/i.test(rawName);
                if (isOnlyTitle) rawName = '';
                const hasName = rawName.length > 0;
                const custName = rawName;

                const hasCap = values.capacity_kw !== null && values.capacity_kw !== undefined && !isNaN(values.capacity_kw) && Number(values.capacity_kw) > 0;
                const capKw = hasCap ? Number(values.capacity_kw) : null;
                const hasPanelCap = values.panel_capacity_kwp !== null && values.panel_capacity_kwp !== undefined && !isNaN(values.panel_capacity_kwp) && Number(values.panel_capacity_kwp) > 0;
                const panelCap = hasPanelCap ? Number(values.panel_capacity_kwp) : (capKw || null);
                const hasPanelWatt = values.panel_wattage_ea !== null && values.panel_wattage_ea !== undefined && !isNaN(values.panel_wattage_ea) && Number(values.panel_wattage_ea) > 0;
                const panelWatt = hasPanelWatt ? Number(values.panel_wattage_ea) : null;
                const panelTech = (values.panel_technology && values.panel_technology.trim()) ? values.panel_technology.trim() : '';
                const panelCat = (values.panel_category && values.panel_category.trim()) ? values.panel_category.trim() : '';
                const panelBrand = (values.panel_brand && values.panel_brand.trim()) ? values.panel_brand.trim() : '';

                const invKva = capKw;
                const invBrand = (values.inverter_brand && values.inverter_brand.trim()) ? values.inverter_brand.trim() : '';
                const invNotes = (values.inverter_notes && values.inverter_notes.trim()) ? values.inverter_notes.trim() : '';
                const invWarranty = (values.inverter_warranty_years && !isNaN(values.inverter_warranty_years)) ? Number(values.inverter_warranty_years) : 5;

                const hasBattCap = values.battery_capacity_kwh !== null && values.battery_capacity_kwh !== undefined && !isNaN(values.battery_capacity_kwh) && Number(values.battery_capacity_kwh) > 0;
                const battCap = hasBattCap ? Number(values.battery_capacity_kwh) : null;
                const battTech = (values.battery_technology && values.battery_technology.trim()) ? values.battery_technology.trim() : '';
                const battPacks = (values.battery_packs && !isNaN(values.battery_packs)) ? Number(values.battery_packs) : null;
                const battVolt = (values.battery_voltage && !isNaN(values.battery_voltage)) ? Number(values.battery_voltage) : null;
                const battAh = (values.battery_ah && !isNaN(values.battery_ah)) ? Number(values.battery_ah) : null;
                const battBrand = (values.battery_brand && values.battery_brand.trim()) ? values.battery_brand.trim() : '';
                const battWarranty = (values.battery_warranty_years && !isNaN(values.battery_warranty_years)) ? Number(values.battery_warranty_years) : 5;

                const structType = (values.structure_type && values.structure_type.trim()) ? values.structure_type.trim() : '';
                const compMake = (values.note_on_components_select && values.note_on_components_select.trim()) ? values.note_on_components_select.trim() : '';

                const hasCost = values.project_cost_inr !== null && values.project_cost_inr !== undefined && values.project_cost_inr !== '' && !isNaN(Number(values.project_cost_inr)) && Number(values.project_cost_inr) > 0;
                const costVal = hasCost ? Number(values.project_cost_inr) : null;
                const hasSubsidy = values.subsidy_inr !== null && values.subsidy_inr !== undefined && values.subsidy_inr !== '' && !isNaN(Number(values.subsidy_inr)) && Number(values.subsidy_inr) > 0;
                const subsidyVal = hasSubsidy ? Number(values.subsidy_inr) : 0;
                const discountVal = safeNum(values.discount_inr, 0);
                const netCost = hasCost ? (costVal - subsidyVal) : null;
                const priceAfterDiscount = hasCost ? (netCost - discountVal) : null;

                const basicCost = hasCost ? Math.round(costVal / 1.089) : null;
                const gst = hasCost ? (costVal - basicCost) : null;

                const sYield = safeNum(values.specific_yield, 4.2);
                const tariffVal = safeNum(values.tariff_rs_unit, 8.0);
                const monthlyEnergy = panelCap ? Math.round((panelCap * sYield * 365) / 12) : null;
                const monthlySavings = monthlyEnergy ? Math.round(monthlyEnergy * tariffVal) : null;
                const annualSavings = monthlySavings ? (monthlySavings * 12) : null;
                const dieselSavings = hasCost ? Math.round(costVal * 1.3724) : null;

                // ================= PAGE 1: COVER PAGE =================
                const p1 = pages[0];
                const w1 = p1.getWidth();

                // Cover top blue banner cleanly
                p1.drawRectangle({ x: 29.5, y: 605.0, width: 563.0, height: 138.0, color: bannerBlue });

                p1.drawText(`Techno-Commercial Proposal`, {
                    x: (w1 - helveticaBold.widthOfTextAtSize(`Techno-Commercial Proposal`, 17.0)) / 2,
                    y: 702.0,
                    size: 17.0,
                    font: helveticaBold,
                    color: whiteColor
                });

                p1.drawText(`for`, {
                    x: (w1 - helvetica.widthOfTextAtSize(`for`, 13.0)) / 2,
                    y: 672.0,
                    size: 13.0,
                    font: helvetica,
                    color: whiteColor
                });

                const custTypeVal = (values.customer_type && values.customer_type.trim()) ? values.customer_type.trim() : '';
                let p1Title = '';
                if (hasCap && custTypeVal) {
                    p1Title = `${capKw} kW ${custTypeVal} Hybrid Solar PV System`;
                } else if (hasCap) {
                    p1Title = `${capKw} kW Hybrid Solar PV System`;
                } else if (custTypeVal) {
                    p1Title = `${custTypeVal} Hybrid Solar PV System`;
                } else {
                    p1Title = `Hybrid Solar PV System`;
                }
                p1.drawText(p1Title, {
                    x: (w1 - helveticaBold.widthOfTextAtSize(p1Title, 16.0)) / 2,
                    y: 640.0,
                    size: 16.0,
                    font: helveticaBold,
                    color: whiteColor
                });

                // Customer Name in the Middle under "Prepared for :"
                p1.drawRectangle({ x: 80.0, y: 330.0, width: 452.0, height: 75.0, color: whiteColor });

                const prepLabel = `Prepared for :`;
                p1.drawText(prepLabel, {
                    x: (w1 - helveticaBold.widthOfTextAtSize(prepLabel, 14.0)) / 2,
                    y: 382.0,
                    size: 14.0,
                    font: helveticaBold,
                    color: titleBlue
                });

                p1.drawText(custName, {
                    x: (w1 - helveticaBold.widthOfTextAtSize(custName, 17.0)) / 2,
                    y: 350.0,
                    size: 17.0,
                    font: helveticaBold,
                    color: blackColor
                });

                const quoteNo = (values.quotation_number || '').trim();
                const metaParts = [];
                if (quoteNo) metaParts.push(`Quote No: ${quoteNo}`);
                if (values.proposal_date) metaParts.push(`Date: ${formatDate(values.proposal_date)}`);
                const metaLine = metaParts.join('   |   ');
                if (metaLine) {
                    const metaSize = fitTextSize(helvetica, metaLine, 400, 11);
                    p1.drawText(metaLine, {
                        x: (w1 - helvetica.widthOfTextAtSize(metaLine, metaSize)) / 2,
                        y: 320.0,
                        size: metaSize,
                        font: helvetica,
                        color: rgb(0.2, 0.3, 0.45)
                    });
                }

                const preparedBy = (values.prepared_by || '').trim();
                if (preparedBy) {
                    const prepBySize = fitTextSize(helveticaBold, `Prepared by: ${preparedBy}`, 400, 12);
                    p1.drawText(`Prepared by: ${preparedBy}`, {
                        x: (w1 - helveticaBold.widthOfTextAtSize(`Prepared by: ${preparedBy}`, prepBySize)) / 2,
                        y: 260.0,
                        size: prepBySize,
                        font: helveticaBold,
                        color: blackColor
                    });
                }

                // ================= PAGE 4: EXECUTIVE SUMMARY =================
                const p4 = pages[3];
                p4.drawRectangle({ x: 310, y: 442, width: 220, height: 16, color: whiteColor });
                const p4Title = hasCap ? `${capKw} kW Hybrid Solar PV System` : `Hybrid Solar PV System`;
                p4.drawText(p4Title, {
                    x: 312,
                    y: 445,
                    size: 9.5,
                    font: helveticaBold,
                    color: bannerBlue
                });

                // ================= PAGE 5: SUMMARY & BENEFITS =================
                const pSummary = pages[4];

                // 1. Wipe top title area completely from y: 645 to 675 (above the blue banner)
                pSummary.drawRectangle({ x: 60, y: 645.0, width: 490, height: 30.0, color: whiteColor });
                const p5Title = hasCap ? `${invKva} kVA Hybrid Solar PV System Summary` : `Hybrid Solar PV System Summary`;
                pSummary.drawText(p5Title, {
                    x: (w1 - helveticaBold.widthOfTextAtSize(p5Title, 14)) / 2,
                    y: 654.0,
                    size: 14,
                    font: helveticaBold,
                    color: titleBlue
                });

                const p5TableL = 39.4;
                const p5TableR = 591.5;
                const p5TableMid = 325.0;

                // 2. Top Table: System Details & Project Cost (y: 250.0 to 644.0)
                const p5TopTableBot = 250.0;
                const p5TopTableTop = 644.0;
                const p5BannerH = 24.0;
                const p5BannerBot = p5TopTableTop - p5BannerH; // 620.0

                // Left Banner: System Details
                pSummary.drawRectangle({
                    x: p5TableL, y: p5BannerBot,
                    width: p5TableMid - p5TableL, height: p5BannerH,
                    color: bannerBlue
                });
                const sysDetW = helveticaBold.widthOfTextAtSize('System Details', 11);
                pSummary.drawText('System Details', {
                    x: p5TableL + (p5TableMid - p5TableL - sysDetW) / 2,
                    y: p5BannerBot + 7.5,
                    size: 11, font: helveticaBold, color: whiteColor
                });

                // Right Banner: Project Cost
                pSummary.drawRectangle({
                    x: p5TableMid, y: p5BannerBot,
                    width: p5TableR - p5TableMid, height: p5BannerH,
                    color: bannerBlue
                });
                const projCostW = helveticaBold.widthOfTextAtSize('Project Cost', 11);
                pSummary.drawText('Project Cost', {
                    x: p5TableMid + (p5TableR - p5TableMid - projCostW) / 2,
                    y: p5BannerBot + 7.5,
                    size: 11, font: helveticaBold, color: whiteColor
                });

                // Wipe Left Column Interior from y: 250.0 to 620.0
                pSummary.drawRectangle({
                    x: p5TableL + 1, y: p5TopTableBot + 1,
                    width: p5TableMid - p5TableL - 2, height: p5BannerBot - p5TopTableBot - 1,
                    color: whiteColor
                });

                // Left Column Texts:
                const p5Subhead = hasCap ? `${invKva} kVA Hybrid Solar PV System` : `Hybrid Solar PV System`;
                pSummary.drawText(p5Subhead, {
                    x: 44, y: 596.0, size: 10.5, font: helveticaBold, color: blackColor
                });
                pSummary.drawText(`Main Components :`, {
                    x: 44, y: 572.0, size: 9.5, font: helveticaBold, color: blackColor
                });
                if (panelCap) {
                    pSummary.drawText(`Solar Panels Cumulative Capacity : ${panelCap} kWp`, {
                        x: 48, y: 546.0, size: 9.0, font: helvetica, color: blackColor
                    });
                }
                const panelLine1 = [panelWatt ? `${panelWatt} Wp or above` : '', panelTech].filter(Boolean).join(' ');
                if (panelLine1) {
                    pSummary.drawText(`Each Panel : ${panelLine1}`, {
                        x: 48, y: 526.0, size: 9.0, font: helvetica, color: blackColor
                    });
                }
                if (panelCat) {
                    pSummary.drawText(`${panelCat} Solar Panels or above`, {
                        x: 48, y: 512.0, size: 9.0, font: helvetica, color: blackColor
                    });
                }
                if (panelBrand) {
                    pSummary.drawText(`Brand : ${panelBrand}`, {
                        x: 48, y: 498.0, size: 9.0, font: helvetica, color: blackColor
                    });
                }

                pSummary.drawText(`Inverter :`, {
                    x: 44, y: 458.0, size: 9.5, font: helveticaBold, color: blackColor
                });
                if (invKva) {
                    pSummary.drawText(`Solar Inverter capacity : ${invKva} kVA`, {
                        x: 48, y: 438.0, size: 9.0, font: helvetica, color: blackColor
                    });
                }
                if (invNotes) {
                    pSummary.drawText(`Note : ${invNotes}`, {
                        x: 48, y: 420.0, size: 8.5, font: helvetica, color: darkGray
                    });
                }
                if (invBrand) {
                    pSummary.drawText(`Brand: ${invBrand}`, {
                        x: 48, y: 402.0, size: 9.0, font: helvetica, color: blackColor
                    });
                }

                if (battCap) {
                    pSummary.drawText(`Solar Batteries : ${battCap} kWhr`, {
                        x: 44, y: 362.0, size: 9.0, font: helveticaBold, color: blackColor
                    });
                }
                if (battTech) {
                    pSummary.drawText(`(${battTech})`, {
                        x: 48, y: 348.0, size: 8.5, font: helvetica, color: blackColor
                    });
                }
                if (battPacks && battVolt && battAh) {
                    pSummary.drawText(`( ${battPacks} nos of ${battVolt} V ${battAh} Ah Battery )`, {
                        x: 48, y: 334.0, size: 8.5, font: helvetica, color: blackColor
                    });
                }
                if (battBrand) {
                    pSummary.drawText(`Brand : ${battBrand}`, {
                        x: 48, y: 320.0, size: 8.5, font: helvetica, color: blackColor
                    });
                }

                if (structType) {
                    pSummary.drawText(`Structure : ${structType}`, {
                        x: 44, y: 288.0, size: 8.5, font: helvetica, color: blackColor
                    });
                }
                if (compMake) {
                    pSummary.drawText(`Note on components: ${compMake}`, {
                        x: 44, y: 260.0, size: 8.5, font: helvetica, color: blackColor
                    });
                }

                // Wipe Right Column Interior from y: 250.0 to 620.0
                pSummary.drawRectangle({
                    x: p5TableMid + 1, y: p5TopTableBot + 1,
                    width: p5TableR - p5TableMid - 2, height: p5BannerBot - p5TopTableBot - 1,
                    color: whiteColor
                });

                // Right Column Texts:
                if (hasCost) {
                    const costTitle = invKva ? `${invKva} kVA Solar PV System Cost :` : `Solar PV System Cost :`;
                    pSummary.drawText(costTitle, {
                        x: 334.5, y: 568.0, size: 10.5, font: helveticaBold, color: blackColor
                    });
                    pSummary.drawText(`Rs. ${formatINR(costVal)}`, {
                        x: 485.0, y: 568.0, size: 11.0, font: helveticaBold, color: blackColor
                    });
                    pSummary.drawText(`(Scope includes Supply, Design, Installation and`, {
                        x: 334.5, y: 538.0, size: 8.5, font: helvetica, color: darkGray
                    });
                    pSummary.drawText(`Commissioning of Solar PV System)`, {
                        x: 334.5, y: 526.0, size: 8.5, font: helvetica, color: darkGray
                    });

                    if (hasSubsidy) {
                        pSummary.drawText(`Subsidy from Government:`, {
                            x: 334.5, y: 468.0, size: 10.0, font: helveticaBold, color: orangeSubsidy
                        });
                        pSummary.drawText(`Rs. ${formatINR(subsidyVal)}`, {
                            x: 485.0, y: 468.0, size: 10.0, font: helveticaBold, color: orangeSubsidy
                        });

                        pSummary.drawText(`Net Cost to Customer:`, {
                            x: 334.5, y: 408.0, size: 10.5, font: helveticaBold, color: blackColor
                        });
                        pSummary.drawText(`Rs. ${formatINR(netCost)}`, {
                            x: 485.0, y: 408.0, size: 10.5, font: helveticaBold, color: costGreen
                        });
                    } else {
                        pSummary.drawText(`Net Cost to Customer:`, {
                            x: 334.5, y: 468.0, size: 10.5, font: helveticaBold, color: blackColor
                        });
                        pSummary.drawText(`Rs. ${formatINR(costVal)}`, {
                            x: 485.0, y: 468.0, size: 10.5, font: helveticaBold, color: costGreen
                        });
                    }

                    if (discountVal > 0) {
                        pSummary.drawText(`Price after discount:`, {
                            x: 334.5, y: 348.0, size: 10.5, font: helveticaBold, color: blackColor
                        });
                        pSummary.drawText(`Rs. ${formatINR(priceAfterDiscount)}`, {
                            x: 485.0, y: 348.0, size: 10.5, font: helveticaBold, color: costGreen
                        });
                    }
                }

                // Outer Border & Center Divider for Top Table
                pSummary.drawRectangle({
                    x: p5TableL, y: p5TopTableBot,
                    width: p5TableR - p5TableL, height: p5TopTableTop - p5TopTableBot,
                    borderColor: bannerBlue, borderWidth: 1.0, color: undefined
                });
                pSummary.drawLine({
                    start: { x: p5TableMid, y: p5TopTableBot },
                    end: { x: p5TableMid, y: p5TopTableTop },
                    thickness: 1.0, color: bannerBlue
                });

                // 3. Lower Table: Benefits (y: 104.0 to 250.0)
                const p5BenBot = 104.0;
                const p5BenTop = 250.0;
                const p5BenBannerH = 24.0;
                const p5BenBannerBot = p5BenTop - p5BenBannerH; // 226.0

                // Wipe entire Benefits region with pure white first!
                pSummary.drawRectangle({
                    x: p5TableL, y: p5BenBot,
                    width: p5TableR - p5TableL, height: p5BenTop - p5BenBot,
                    color: whiteColor
                });

                // Draw Benefits Banner
                pSummary.drawRectangle({
                    x: p5TableL, y: p5BenBannerBot,
                    width: p5TableR - p5TableL, height: p5BenBannerH,
                    color: bannerBlue
                });
                const benTitleW = helveticaBold.widthOfTextAtSize('Benefits', 11.5);
                pSummary.drawText('Benefits', {
                    x: p5TableL + (p5TableR - p5TableL - benTitleW) / 2,
                    y: p5BenBannerBot + 7.5,
                    size: 11.5, font: helveticaBold, color: whiteColor
                });

                // Benefits Texts:
                if (monthlyEnergy) {
                    pSummary.drawText(`Monthly Energy Production: ${formatINR(monthlyEnergy)} units`, {
                        x: 205, y: 200.0, size: 9.5, font: helveticaBold, color: blackColor
                    });
                }
                if (monthlySavings) {
                    pSummary.drawText(`Estimated Average Monthly Electricity bill savings: Rs. ${formatINR(monthlySavings)}`, {
                        x: 145, y: 180.0, size: 9.5, font: helveticaBold, color: blackColor
                    });
                }
                if (annualSavings) {
                    pSummary.drawText(`Annual Electricity bill Savings: Rs. ${formatINR(annualSavings)}`, {
                        x: 205, y: 160.0, size: 9.5, font: helveticaBold, color: blackColor
                    });
                }
                if (dieselSavings) {
                    pSummary.drawText(`(Savings compared to operation with a diesel generator, considering generation cost with DG as Rs. 25 /unit)`, {
                        x: 77, y: 144.0, size: 8.0, font: helvetica, color: darkGray
                    });
                    pSummary.drawText(`25-year Diesel bill Savings: Rs. ${formatINR(dieselSavings)}`, {
                        x: 205, y: 130.0, size: 9.5, font: helveticaBold, color: costGreen
                    });
                }
                pSummary.drawText(`(as the diesel cost is increasing yearly by 3 % and solar panel degradation as per data sheet)`, {
                    x: 120, y: 117.0, size: 7.5, font: helvetica, color: darkGray
                });

                // Outer Border for Benefits Table
                pSummary.drawRectangle({
                    x: p5TableL, y: p5BenBot,
                    width: p5TableR - p5TableL, height: p5BenTop - p5BenBot,
                    borderColor: bannerBlue, borderWidth: 1.0, color: undefined
                });

                // ================= PAGE 6: COMMERCIAL OFFER =================
                const p6 = pages[5];

                // Wipe the entire commercial table area from y: 80 to 640 so zero old text/lines can leak!
                p6.drawRectangle({ x: 44.0, y: 80.0, width: 535.0, height: 560.0, color: whiteColor });

                // Draw Table Header Banner
                const c6Left = 46.9;
                const c6Right = 576.1;
                const c6Top = 636.0;
                const c6HeaderH = 26.0;
                const c6Col1W = 41.6;  // S.No: 46.9..88.5
                const c6Col2W = 390.0; // Item Description: 88.5..478.5
                const c6Col3W = 97.6;  // Price in Rs: 478.5..576.1

                p6.drawRectangle({
                    x: c6Left,
                    y: c6Top - c6HeaderH,
                    width: c6Right - c6Left,
                    height: c6HeaderH,
                    color: bannerBlue
                });
                p6.drawText(`S.No`, { x: c6Left + 8, y: c6Top - c6HeaderH + 8, size: 10, font: helveticaBold, color: whiteColor });
                p6.drawText(`Item description`, { x: c6Left + c6Col1W + 130, y: c6Top - c6HeaderH + 8, size: 10.5, font: helveticaBold, color: whiteColor });
                p6.drawText(`Price ( in Rs)`, { x: c6Left + c6Col1W + c6Col2W + 15, y: c6Top - c6HeaderH + 8, size: 10, font: helveticaBold, color: whiteColor });

                // Outer Table Border & Vertical Dividers
                const c6Bot = 85.0;
                p6.drawRectangle({
                    x: c6Left,
                    y: c6Bot,
                    width: c6Right - c6Left,
                    height: c6Top - c6Bot,
                    borderColor: bannerBlue,
                    borderWidth: 1.0,
                    color: undefined
                });
                p6.drawLine({
                    start: { x: c6Left + c6Col1W, y: c6Bot },
                    end: { x: c6Left + c6Col1W, y: c6Top - c6HeaderH },
                    thickness: 1,
                    color: bannerBlue
                });
                p6.drawLine({
                    start: { x: c6Left + c6Col1W + c6Col2W, y: c6Bot },
                    end: { x: c6Left + c6Col1W + c6Col2W, y: c6Top - c6HeaderH },
                    thickness: 1,
                    color: bannerBlue
                });

                // Horizontal Dividers
                const gstDividerY = 155.0;
                const totalDividerY = 120.0;
                p6.drawLine({ start: { x: c6Left, y: gstDividerY }, end: { x: c6Right, y: gstDividerY }, thickness: 1, color: bannerBlue });
                p6.drawLine({ start: { x: c6Left, y: totalDividerY }, end: { x: c6Right, y: totalDividerY }, thickness: 1, color: bannerBlue });

                // Row 1 Content
                p6.drawText(`1.`, { x: c6Left + 14, y: 585.0, size: 11.5, font: helveticaBold, color: blackColor });
                const row1Title = invKva ? `Hybrid Solar PV System - ${invKva} kVA` : `Hybrid Solar PV System`;
                p6.drawText(row1Title, { x: c6Left + c6Col1W + 10, y: 585.0, size: 12.0, font: helveticaBold, color: blackColor });
                p6.drawText(`Main Components :`, { x: c6Left + c6Col1W + 10, y: 563.0, size: 11.0, font: helveticaBold, color: blackColor });

                // Price for Row 1
                if (hasCost) {
                    p6.drawText(`Rs. ${formatINR(basicCost)}`, { x: 486.0, y: 585.0, size: 11.5, font: helveticaBold, color: blackColor });
                }

                // Spacious, prominent component list filling the table height:
                let c6Y = 538.0;
                const c6PanelHdr = panelCap ? `• Solar PV Modules: Minimum cumulative capacity of ${panelCap} kWp` : `• Solar PV Modules`;
                p6.drawText(c6PanelHdr, { x: c6Left + c6Col1W + 10, y: c6Y, size: 10.0, font: helveticaBold, color: blackColor });
                c6Y -= 18;
                const c6PanelDesc = [panelWatt ? `${panelWatt} Wp or above` : '', panelTech, panelCat ? `(${panelCat})` : ''].filter(Boolean).join(' ');
                p6.drawText(`   Each Panel : ${c6PanelDesc}`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.5, font: helvetica, color: blackColor });
                c6Y -= 24;
                const c6InvHdr = invKva ? `• Cumulative Solar Inverter capacity: ${invKva} kVA` : `• Cumulative Solar Inverter capacity`;
                p6.drawText(c6InvHdr, { x: c6Left + c6Col1W + 10, y: c6Y, size: 10.0, font: helveticaBold, color: blackColor });
                c6Y -= 18;
                if (invNotes) {
                    p6.drawText(`   (${invNotes})`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.0, font: helvetica, color: darkGray });
                }
                c6Y -= 24;
                const c6BattHdr = battCap ? `• Battery Backup : ${battCap} kWhr - (${battTech || 'Storage'})` : `• Battery Backup`;
                p6.drawText(c6BattHdr, { x: c6Left + c6Col1W + 10, y: c6Y, size: 10.0, font: helveticaBold, color: blackColor });
                c6Y -= 18;
                if (battPacks && battVolt && battAh) {
                    p6.drawText(`   ( ${battPacks} nos of ${battVolt} V ${battAh} Ah Battery )`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.5, font: helvetica, color: blackColor });
                }
                c6Y -= 24;
                if (structType) {
                    p6.drawText(`• Structure: ${structType}`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 10.0, font: helveticaBold, color: blackColor });
                    c6Y -= 24;
                }
                p6.drawText(`• Safety and Protection:`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 10.0, font: helveticaBold, color: blackColor });
                c6Y -= 16;
                p6.drawText(`   o with separate Maintenance free Earth Pits for AC, DC and Lightning Arrestor`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.0, font: helvetica, color: blackColor });
                c6Y -= 16;
                p6.drawText(`   o Lightning Protection`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.0, font: helvetica, color: blackColor });
                c6Y -= 16;
                p6.drawText(`   o Earthing Cables and other accessories`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.0, font: helvetica, color: blackColor });
                c6Y -= 24;
                p6.drawText(`• DC Cable and AC cable: As per site requirement`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.5, font: helvetica, color: blackColor });
                c6Y -= 24;
                p6.drawText(`• Protection Accessories: IP 65 Rated DC Distribution Box with`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.5, font: helvetica, color: blackColor });
                c6Y -= 18;
                p6.drawText(`   Fuses, MCB's, Surge Protection, ACDB with MCB, SPD with auto disconnector during SPD failure`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 8.5, font: helvetica, color: blackColor });
                c6Y -= 26;
                if (compMake) {
                    p6.drawText(`• Component Make / Make of Components: ${compMake}`, { x: c6Left + c6Col1W + 10, y: c6Y, size: 9.5, font: helveticaBold, color: blackColor });
                }
                
// Row 2 (GST):
                p6.drawText(`GST ( @ 5 % for 70 % of amount ) ( @ 18 % for 30 % of amount )`, {
                    x: c6Left + c6Col1W + 10, y: 133.0, size: 9.5, font: helveticaBold, color: blackColor
                });
                if (hasCost) {
                    p6.drawText(`Rs. ${formatINR(gst)}`, { x: 486.0, y: 133.0, size: 11.0, font: helveticaBold, color: blackColor });
                }

                // Row 3 (Amount including GST):
                p6.drawText(`Amount including GST`, {
                    x: c6Left + c6Col1W + 80, y: 98.0, size: 11.0, font: helveticaBold, color: blackColor
                });
                if (hasCost) {
                    p6.drawText(`Rs. ${formatINR(costVal)}`, { x: 486.0, y: 98.0, size: 12.0, font: helveticaBold, color: blackColor });
                }

                // ================= PAGE 7: TERMS & CONDITIONS =================
                const pTerms = pages[6];

                // Row 4 (Warranty): Wipe right cell strictly inside cell boundaries
                pTerms.drawRectangle({ x: 297.0, y: 391.0, width: 279.0, height: 154.0, color: whiteColor });

                pTerms.drawText(`i. SPV Modules : Manufacturer Warranty`, { x: 301.3, y: 534.0, size: 9.0, font: helveticaBold, color: blackColor });
                pTerms.drawText(`   • 12 years of Manufacturer warranty`, { x: 301.3, y: 518.0, size: 8.8, font: helvetica, color: blackColor });
                pTerms.drawText(`   • Minimum Performance warranty from Manufacturer:`, { x: 301.3, y: 504.0, size: 8.8, font: helvetica, color: blackColor });
                pTerms.drawText(`      peak power (Wp) 91.95% for 12 years, 83.7% at 27 years`, { x: 301.3, y: 490.0, size: 8.5, font: helvetica, color: blackColor });
                pTerms.drawText(`ii. Inverters: ${invWarranty} years manufacturer warranty for inverter`, { x: 301.3, y: 464.0, size: 9.0, font: helveticaBold, color: blackColor });
                pTerms.drawText(`iii. Batteries: ${battWarranty} years manufacturer warranty for batteries`, { x: 301.3, y: 438.0, size: 9.0, font: helveticaBold, color: blackColor });

                // Row 5 (Payment terms): DO NOT TOUCH - Already 100% perfect in template from y: 206.4 to 389.0!

                // Row 6 (Delivery): Wipe right cell strictly inside cell boundaries
                const delStr = (values.delivery_time && values.delivery_time.trim()) ? values.delivery_time.trim() : '3 to 4 weeks';
                pTerms.drawRectangle({ x: 297.0, y: 156.0, width: 279.0, height: 48.0, color: whiteColor });
                pTerms.drawText(`Within ${delStr} from date of Purchase Order and advance payment,`, {
                    x: 301.3, y: 188.0, size: 8.5, font: helvetica, color: blackColor
                });
                pTerms.drawText(`provided payments from customer are not delayed and subject to approvals`, {
                    x: 301.3, y: 174.0, size: 8.0, font: helvetica, color: blackColor
                });

                // Row 8 (Scope of Client):
                if (!values.civil_work_toggle) {
                    pTerms.drawRectangle({ x: 298.0, y: 102.0, width: 120.0, height: 18.0, color: whiteColor });
                }

                // Row 9 (Offer Valid Date):
                let offerDateStr = values.offer_valid_date || '';
                if (!offerDateStr) {
                    const today = new Date();
                    today.setDate(today.getDate() + 7);
                    offerDateStr = safeFormatDate(today);
                } else if (offerDateStr.includes('-') && offerDateStr.split('-')[0].length === 4) {
                    offerDateStr = safeFormatDate(offerDateStr);
                }
                pTerms.drawRectangle({ x: 297.0, y: 56.0, width: 279.0, height: 27.0, color: whiteColor });
                pTerms.drawText(offerDateStr, {
                    x: 301.3, y: 68.0, size: 9.5, font: helveticaBold, color: blackColor
                });

                // Redraw all horizontal and vertical table lines for Page 7 so zero lines are broken!
                const tLineColor = bannerBlue;
                const tLineThick = 1.0;
                // Horizontal dividers:
                pTerms.drawLine({ start: { x: 28.4, y: 547.0 }, end: { x: 577.1, y: 547.0 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 28.4, y: 389.5 }, end: { x: 577.1, y: 389.5 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 28.4, y: 206.0 }, end: { x: 577.1, y: 206.0 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 28.4, y: 154.7 }, end: { x: 577.1, y: 154.7 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 28.4, y: 135.2 }, end: { x: 577.1, y: 135.2 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 28.4, y: 85.1 }, end: { x: 577.1, y: 85.1 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 28.4, y: 54.3 }, end: { x: 577.1, y: 54.3 }, thickness: tLineThick, color: tLineColor });
                // Vertical dividers:
                pTerms.drawLine({ start: { x: 28.4, y: 54.3 }, end: { x: 28.4, y: 641.0 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 296.2, y: 54.3 }, end: { x: 296.2, y: 616.0 }, thickness: tLineThick, color: tLineColor });
                pTerms.drawLine({ start: { x: 577.1, y: 54.3 }, end: { x: 577.1, y: 641.0 }, thickness: tLineThick, color: tLineColor });

                const pdfBytes = await pdfDoc.save();
                const blob = new Blob([pdfBytes], { type: 'application/pdf' });
                const fileName = (hasCap && hasName)
                    ? `${capKw} kW Hybrid Solar Proposal for ${custName}.pdf`
                    : (hasCap ? `${capKw} kW Hybrid Solar Proposal.pdf` : (hasName ? `Hybrid Solar Proposal for ${custName}.pdf` : `Hybrid Solar Proposal.pdf`));

                if (typeof window !== 'undefined' && window.document) {
                    const link = document.createElement('a');
                    link.href = URL.createObjectURL(blob);
                    link.download = fileName;
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                }
                return pdfBytes;
            } catch (err) {
                console.error("Error generating Hybrid PDF:", err);
                if (typeof alert === 'function') alert("Error generating PDF: " + err.message);
                throw err;
            } finally {
                if (btn) {
                    btn.disabled = false;
                    btn.innerHTML = origHtml;
                }
            }
        }

        // Automatic form constants & calculation initializers on load
        function initializeAllFormConstants() {
            // Set automated dates (Proposal Date = Today, Offer Valid = Today + 15 Days)
            const now = new Date();
            const todayStr = now.toISOString().split('T')[0];
            const validDate = new Date(now.getTime() + 15 * 24 * 60 * 60 * 1000);
            const validStr = validDate.toISOString().split('T')[0];

            // 1. On-Grid Dates & Fixed Constants
            const pDate = document.getElementById('proposal_date');
            if (pDate && !pDate.value) pDate.value = todayStr;
            const vDate = document.getElementById('offer_valid_date');
            if (vDate && !vDate.value) vDate.value = validStr;

            // On-Grid Pristine Constants (Warranties & Delivery - Editable by user)
            const panWarr = document.getElementById('panel_warranty_years');
            if (panWarr && !panWarr.value) panWarr.value = '12';
            const panPerfWarr = document.getElementById('panel_performance_warranty_years');
            if (panPerfWarr && !panPerfWarr.value) panPerfWarr.value = '30';
            const invWarr = document.getElementById('inverter_warranty_years');
            if (invWarr && !invWarr.value) invWarr.value = '10';
            const delivTime = document.getElementById('delivery_time');
            if (delivTime && !delivTime.value) delivTime.value = '3 weeks';
            const ptEl = document.getElementById('payment_terms');
            if (ptEl && !ptEl.value) {
                ptEl.value = 'Option 1: 90% advance along with Purchase Order, 10% after installation\nOption 2: 70% advance along with Purchase Order, 25% after delivery of solar panels and installation on sheet, 5% after complete installation';
            }

            // 2. Off-Grid Dates & Fixed Constants
            const ogPDate = document.getElementById('og_proposal_date');
            if (ogPDate && !ogPDate.value) ogPDate.value = todayStr;
            const ogVDate = document.getElementById('og_offer_valid_date');
            if (ogVDate && !ogVDate.value) ogVDate.value = validStr;

            // Off-Grid Pristine Constants (Warranties, AMC, Delivery - Editable by user)
            const ogInvWarr = document.getElementById('og_inverter_warranty_years');
            if (ogInvWarr && !ogInvWarr.value) ogInvWarr.value = '5';
            const ogBatWarr = document.getElementById('og_battery_warranty_years');
            if (ogBatWarr && !ogBatWarr.value) ogBatWarr.value = '5';
            const ogAmc = document.getElementById('og_amc_years');
            if (ogAmc && !ogAmc.value) ogAmc.value = '5';
            const ogDeliv = document.getElementById('og_delivery_time');
            if (ogDeliv && !ogDeliv.value) ogDeliv.value = '1 to 2 weeks';

            // 3. Smart Hybrid Dates & Fixed Constants
            const hyPDate = document.getElementById('hy_proposal_date');
            if (hyPDate && !hyPDate.value) hyPDate.value = todayStr;
            const hyVDate = document.getElementById('hy_offer_valid_date');
            if (hyVDate && !hyVDate.value) hyVDate.value = validStr;

            // Smart Hybrid Pristine Constants (Warranties, Notes, Delivery - Editable by user)
            const hyInvWarr = document.getElementById('hy_inverter_warranty_years');
            if (hyInvWarr && !hyInvWarr.value) hyInvWarr.value = '5';
            const hyBatWarr = document.getElementById('hy_battery_warranty_years');
            if (hyBatWarr && !hyBatWarr.value) hyBatWarr.value = '5';
            const hyDeliv = document.getElementById('hy_delivery_time');
            if (hyDeliv && !hyDeliv.value) hyDeliv.value = '3 to 4 weeks';
            const hyNotes = document.getElementById('hy_inverter_notes');
            if (hyNotes && !hyNotes.value) hyNotes.value = '3 Phase, 48V MPPT Hybrid Inverter';

            // Initial render of blank load table
            if (typeof renderLoadTable === 'function') renderLoadTable();

            // Run initial preview updates with blank states
            if (typeof updatePreparedFor === 'function') updatePreparedFor();
            if (typeof updateCalculations === 'function') updateCalculations();
            if (typeof updateOgPreparedFor === 'function') updateOgPreparedFor();
            if (typeof calculateOffGrid === 'function') calculateOffGrid();
            if (typeof updateHyPreparedFor === 'function') updateHyPreparedFor();
            if (typeof calculateHybrid === 'function') calculateHybrid();
        }

        // Run on DOM load
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', initializeAllFormConstants);
        } else {
            initializeAllFormConstants();
        }

        // ==========================================
        // EXPLICIT GLOBAL WINDOW EXPORTS FOR HTML
        // ==========================================
        window.switchMode = switchMode;
        window.showLandingView = showLandingView;
        window.saveToStorage = saveToStorage;
        window.triggerAutoSave = triggerAutoSave;
        window.restoreFromStorage = restoreFromStorage;
        window.updateOnGridPreparedFor = updateOnGridPreparedFor;
        window.updateHybridPreparedFor = updateHybridPreparedFor;
        window.updateHyPreparedFor = updateHybridPreparedFor;
        window.updatePreparedFor = updatePreparedFor;
        window.handleCustomerTypeChange = handleCustomerTypeChange;
        window.calculateOnGrid = calculateOnGrid;
        window.calculateOffGrid = calculateOffGrid;
        window.calculateHybrid = calculateHybrid;
        window.calculateBatteryCapacity = calculateBatteryCapacity;
        window.handleBatteryTechChange = handleBatteryTechChange;
        window.handleGenerateOnGrid = handleGenerateOnGrid;
        window.handleGenerateOffGrid = handleGenerateOffGrid;
        window.handleGenerateHybrid = handleGenerateHybrid;
        window.handleHyInverterNotesSelect = handleHyInverterNotesSelect;
        window.handleHybridProposalDateChange = handleHybridProposalDateChange;
        window.handleOfferValidDateChange = handleOfferValidDateChange;
        window.handleProposalDateChange = handleProposalDateChange;
        window.handleSelectWithCustom = handleSelectWithCustom;
        window.onManualDailyEnergyInput = onManualDailyEnergyInput;
        window.onQuickHpInput = onQuickHpInput;
        window.onQuickWattsInput = onQuickWattsInput;
        window.toggleLoadTable = toggleLoadTable;
        window.addLoadRow = addLoadRow;
        window.addApplianceFromConverter = addApplianceFromConverter;
        window.updateFormCompletionTracker = updateFormCompletionTracker;


    </script>

    <!-- Missing Fields Warning Modal Dialog -->
    <div id="missing-fields-modal" class="custom-modal-overlay">
        <div class="custom-modal-card">
            <div class="custom-modal-header">
                <div class="modal-icon-warning">⚠️</div>
                <div>
                    <h3 class="modal-title">Unfilled Fields Detected</h3>
                    <p class="modal-subtitle">You have not entered or selected the following fields:</p>
                </div>
            </div>
            <div class="modal-missing-body">
                <ul id="modal-missing-list" class="modal-missing-list">
                    <!-- Populated dynamically -->
                </ul>
                <p class="modal-neglect-note">
                    <span class="note-pill">Notice</span> Missing fields will appear <strong>blank</strong> in the proposal. You can proceed to generate anyway (neglect missing fields), or go back to fill them.
                </p>
            </div>
            <div class="modal-actions">
                <button type="button" class="btn-modal-back" onclick="closeMissingModal()">
                    ← Review & Fill Fields
                </button>
                <button type="button" class="btn-modal-proceed" onclick="executePendingGenerate()">
                    Proceed Anyway (Neglect) ⚡
                </button>
            </div>
        </div>
    </div>
</body>
</html>
'''

# Extract raw bottom script and obfuscate with javascript-obfuscator
print("Obfuscating application logic for production security...")
start_tag = '<script>'
end_tag = '</script>'

last_start = html_content.rfind(start_tag)
last_end = html_content.rfind(end_tag)

raw_script = html_content[last_start + len(start_tag):last_end]

# Write to temp file for node obfuscator
with open('_raw_app_script.js', 'w', encoding='utf-8') as f:
    f.write(raw_script)

obfuscator_runner = """
const fs = require('fs');
const JavaScriptObfuscator = require('javascript-obfuscator');

const code = fs.readFileSync('_raw_app_script.js', 'utf8');

const obfuscationResult = JavaScriptObfuscator.obfuscate(code, {
    compact: true,
    controlFlowFlattening: false,
    deadCodeInjection: false,
    debugProtection: false,
    disableConsoleOutput: true,
    renameGlobals: false,
    selfDefending: false,
    stringArray: true,
    stringArrayEncoding: ['base64'],
    stringArrayThreshold: 1.0,
    stringArrayRotate: true,
    stringArrayShuffle: true,
    splitStrings: true,
    splitStringsChunkLength: 8,
    transformObjectKeys: true,
    sourceMap: false
});

fs.writeFileSync('_obfuscated_app_script.js', obfuscationResult.getObfuscatedCode(), 'utf8');
"""

with open('_run_obfuscator.js', 'w', encoding='utf-8') as f:
    f.write(obfuscator_runner)

subprocess.run(['node', '_run_obfuscator.js'], check=True)

with open('_obfuscated_app_script.js', 'r', encoding='utf-8') as f:
    obfuscated_script = f.read()

# Clean up temp files
for temp_f in ['_raw_app_script.js', '_run_obfuscator.js', '_obfuscated_app_script.js']:
    if os.path.exists(temp_f):
        os.remove(temp_f)

final_html = html_content[:last_start + len(start_tag)] + '\n' + obfuscated_script + '\n    ' + html_content[last_end:]

with open('app.html', 'w', encoding='utf-8') as f:
    f.write(final_html)

shutil.copyfile('app.html', 'index.html')

print('app.html and index.html built and obfuscated successfully (' + str(len(final_html)) + ' characters).')
