/**
 * AVA Voice Assistant - System Action Controller
 * Handles system actions like opening applications and web searches
 */

const { spawn, exec } = require('child_process');
const puppeteer = require('puppeteer');
const path = require('path');
const config = require('../../config/default.json');

class ActionController {
    constructor() {
        this.browser = null;
        this.browserPages = new Map();
        this.isWindows = process.platform === 'win32';
        this.isMac = process.platform === 'darwin';
        this.isLinux = process.platform === 'linux';
        
        // Common application mappings
        this.appMappings = {
            'notion': {
                windows: 'Notion.exe',
                mac: 'Notion',
                linux: 'notion-app',
                web: 'https://notion.so'
            },
            'spotify': {
                windows: 'Spotify.exe',
                mac: 'Spotify',
                linux: 'spotify',
                web: 'https://open.spotify.com'
            },
            'chrome': {
                windows: 'chrome.exe',
                mac: 'Google Chrome',
                linux: 'google-chrome'
            },
            'firefox': {
                windows: 'firefox.exe',
                mac: 'Firefox',
                linux: 'firefox'
            },
            'vscode': {
                windows: 'Code.exe',
                mac: 'Visual Studio Code',
                linux: 'code'
            },
            'notepad': {
                windows: 'notepad.exe',
                mac: 'TextEdit',
                linux: 'gedit'
            },
            'calculator': {
                windows: 'calc.exe',
                mac: 'Calculator',
                linux: 'gnome-calculator'
            }
        };
    }

    /**
     * Open an application by name
     */
    async openApplication(appName) {
        try {
            console.log(`Opening application: ${appName}`);
            
            const normalizedName = appName.toLowerCase().trim();
            const appConfig = this.appMappings[normalizedName];
            
            if (!appConfig) {
                // Try to open as generic application
                return await this.openGenericApplication(appName);
            }
            
            let command;
            let args = [];
            
            if (this.isWindows) {
                command = 'start';
                args = ['', appConfig.windows || appName];
            } else if (this.isMac) {
                command = 'open';
                args = ['-a', appConfig.mac || appName];
            } else if (this.isLinux) {
                command = appConfig.linux || appName;
                args = [];
            }
            
            return await this.executeCommand(command, args, `Opening ${appName}`);
            
        } catch (error) {
            console.error(`Failed to open application ${appName}:`, error);
            
            // Fallback: try to open web version if available
            const appConfig = this.appMappings[appName.toLowerCase()];
            if (appConfig && appConfig.web) {
                console.log(`Falling back to web version: ${appConfig.web}`);
                return await this.openWebPage(appConfig.web);
            }
            
            throw new Error(`Failed to open application: ${appName}. ${error.message}`);
        }
    }

    /**
     * Try to open a generic application (not in predefined mappings)
     */
    async openGenericApplication(appName) {
        return new Promise((resolve, reject) => {
            let command;
            let args;
            
            if (this.isWindows) {
                // Try to start the application directly
                command = 'start';
                args = ['', appName];
            } else if (this.isMac) {
                command = 'open';
                args = ['-a', appName];
            } else {
                // Linux - try to execute directly
                command = appName.toLowerCase();
                args = [];
            }
            
            const process = spawn(command, args, { 
                stdio: 'ignore',
                detached: true,
                shell: this.isWindows
            });
            
            process.on('error', (error) => {
                reject(new Error(`Application not found: ${appName}`));
            });
            
            process.on('spawn', () => {
                // Detach the process so it continues running independently
                process.unref();
                resolve({
                    success: true,
                    message: `Successfully opened ${appName}`,
                    action: 'app_launch',
                    app_name: appName
                });
            });
            
            // Timeout after 5 seconds
            setTimeout(() => {
                if (!process.killed) {
                    process.kill();
                    reject(new Error(`Timeout opening application: ${appName}`));
                }
            }, 5000);
        });
    }

    /**
     * Perform web search using browser automation
     */
    async performWebSearch(engine, query) {
        try {
            console.log(`Performing ${engine} search for: ${query}`);
            
            const searchUrls = {
                'google': `https://www.google.com/search?q=${encodeURIComponent(query)}`,
                'wikipedia': `https://en.wikipedia.org/wiki/Special:Search?search=${encodeURIComponent(query)}`,
                'bing': `https://www.bing.com/search?q=${encodeURIComponent(query)}`,
                'duckduckgo': `https://duckduckgo.com/?q=${encodeURIComponent(query)}`
            };
            
            const searchUrl = searchUrls[engine.toLowerCase()];
            if (!searchUrl) {
                throw new Error(`Unsupported search engine: ${engine}`);
            }
            
            // Use browser automation to open search results
            await this.openWebPageWithBrowser(searchUrl);
            
            return {
                success: true,
                message: `Opened ${engine} search results for "${query}"`,
                action: 'web_search',
                engine: engine,
                query: query,
                url: searchUrl
            };
            
        } catch (error) {
            console.error(`Web search failed:`, error);
            throw new Error(`Web search failed: ${error.message}`);
        }
    }

    /**
     * Open a web page using the default browser
     */
    async openWebPage(url) {
        try {
            let command;
            let args;
            
            if (this.isWindows) {
                command = 'start';
                args = ['', url];
            } else if (this.isMac) {
                command = 'open';
                args = [url];
            } else {
                command = 'xdg-open';
                args = [url];
            }
            
            return await this.executeCommand(command, args, `Opening ${url}`);
            
        } catch (error) {
            console.error(`Failed to open web page:`, error);
            throw new Error(`Failed to open web page: ${error.message}`);
        }
    }

    /**
     * Open web page using Puppeteer for more control
     */
    async openWebPageWithBrowser(url) {
        try {
            if (!this.browser) {
                await this.initializeBrowser();
            }
            
            const page = await this.browser.newPage();
            
            // Set viewport
            await page.setViewport(config.browser.viewport);
            
            // Navigate to URL
            await page.goto(url, { 
                waitUntil: 'networkidle2',
                timeout: config.browser.timeout
            });
            
            // Store page reference for potential future use
            const pageId = Date.now().toString();
            this.browserPages.set(pageId, page);
            
            console.log(`Successfully opened ${url} in browser`);
            
            return {
                success: true,
                message: `Successfully opened ${url}`,
                page_id: pageId,
                url: url
            };
            
        } catch (error) {
            console.error(`Browser automation failed:`, error);
            throw new Error(`Browser automation failed: ${error.message}`);
        }
    }

    /**
     * Initialize Puppeteer browser
     */
    async initializeBrowser() {
        try {
            console.log('Initializing browser for automation...');
            
            this.browser = await puppeteer.launch({
                headless: config.browser.headless,
                defaultViewport: config.browser.viewport,
                args: [
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            });
            
            console.log('Browser initialized successfully');
            
        } catch (error) {
            console.error('Failed to initialize browser:', error);
            throw new Error(`Failed to initialize browser: ${error.message}`);
        }
    }

    /**
     * Execute system command with proper error handling
     */
    async executeCommand(command, args, description) {
        return new Promise((resolve, reject) => {
            console.log(`Executing: ${command} ${args.join(' ')}`);
            
            const process = spawn(command, args, {
                stdio: 'ignore',
                detached: true,
                shell: this.isWindows
            });
            
            process.on('error', (error) => {
                console.error(`Command execution failed:`, error);
                reject(new Error(`Command execution failed: ${error.message}`));
            });
            
            process.on('spawn', () => {
                // Detach the process so it continues running independently
                process.unref();
                resolve({
                    success: true,
                    message: description || 'Command executed successfully',
                    command: command,
                    args: args
                });
            });
            
            // Timeout after 10 seconds
            setTimeout(() => {
                if (!process.killed) {
                    process.kill();
                    reject(new Error(`Command timeout: ${command}`));
                }
            }, 10000);
        });
    }

    /**
     * Execute system command and capture output
     */
    async executeCommandWithOutput(command) {
        return new Promise((resolve, reject) => {
            exec(command, { timeout: 10000 }, (error, stdout, stderr) => {
                if (error) {
                    reject(new Error(`Command failed: ${error.message}`));
                    return;
                }
                
                resolve({
                    success: true,
                    stdout: stdout.trim(),
                    stderr: stderr.trim()
                });
            });
        });
    }

    /**
     * Get list of running applications (Windows only for now)
     */
    async getRunningApplications() {
        try {
            if (this.isWindows) {
                const result = await this.executeCommandWithOutput('tasklist /fo csv');
                // Parse CSV output to get application list
                const lines = result.stdout.split('\n');
                const apps = lines.slice(1).map(line => {
                    const parts = line.split(',');
                    return parts[0] ? parts[0].replace(/"/g, '') : null;
                }).filter(Boolean);
                
                return {
                    success: true,
                    applications: apps
                };
            } else {
                // For Mac/Linux, this would require different commands
                return {
                    success: false,
                    message: 'Getting running applications not supported on this platform'
                };
            }
        } catch (error) {
            console.error('Failed to get running applications:', error);
            return {
                success: false,
                error: error.message
            };
        }
    }

    /**
     * Close browser and cleanup resources
     */
    async cleanup() {
        try {
            console.log('Cleaning up ActionController resources...');
            
            // Close all browser pages
            for (const [pageId, page] of this.browserPages) {
                try {
                    await page.close();
                } catch (error) {
                    console.warn(`Failed to close page ${pageId}:`, error);
                }
            }
            this.browserPages.clear();
            
            // Close browser
            if (this.browser) {
                await this.browser.close();
                this.browser = null;
            }
            
            console.log('ActionController cleanup completed');
            
        } catch (error) {
            console.error('ActionController cleanup failed:', error);
        }
    }

    /**
     * Get system information
     */
    getSystemInfo() {
        return {
            platform: process.platform,
            arch: process.arch,
            node_version: process.version,
            is_windows: this.isWindows,
            is_mac: this.isMac,
            is_linux: this.isLinux,
            supported_apps: Object.keys(this.appMappings)
        };
    }
}

module.exports = ActionController;