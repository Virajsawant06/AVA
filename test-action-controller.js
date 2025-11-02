/**
 * Test script for ActionController functionality
 * Tests web search, app opening, and file operations
 */

const ActionController = require('./src/controller/actionController');

async function testActionController() {
    console.log('Testing AVA Action Controller...\n');
    
    const actionController = new ActionController();
    
    try {
        // Test 1: System Information
        console.log('System Information:');
        const systemInfo = actionController.getSystemInfo();
        console.log(JSON.stringify(systemInfo, null, 2));
        console.log('');
        
        // Test 2: Open Calculator
        console.log('Testing app launch - Calculator...');
        try {
            const calcResult = await actionController.openApplication('calculator');
            console.log('Calculator result:', calcResult);
        } catch (error) {
            console.log('Calculator failed:', error.message);
        }
        console.log('');
        
        // Test 3: Open Notepad
        console.log('Testing app launch - Notepad...');
        try {
            const notepadResult = await actionController.openApplication('notepad');
            console.log('Notepad result:', notepadResult);
        } catch (error) {
            console.log('Notepad failed:', error.message);
        }
        console.log('');
        
        // Test 4: Web Search - Google
        console.log('Testing web search - Google...');
        try {
            const googleResult = await actionController.performWebSearch('google', 'weather today');
            console.log('Google search result:', googleResult);
        } catch (error) {
            console.log('Google search failed:', error.message);
        }
        console.log('');
        
        // Test 5: Web Search - Wikipedia
        console.log('Testing web search - Wikipedia...');
        try {
            const wikiResult = await actionController.performWebSearch('wikipedia', 'artificial intelligence');
            console.log('Wikipedia search result:', wikiResult);
        } catch (error) {
            console.log('Wikipedia search failed:', error.message);
        }
        console.log('');
        
        // Test 6: Try to open VS Code (if available)
        console.log('💻 Testing app launch - VS Code...');
        try {
            const vscodeResult = await actionController.openApplication('vscode');
            console.log('VS Code result:', vscodeResult);
        } catch (error) {
            console.log('VS Code failed:', error.message);
        }
        console.log('');
        
        // Test 7: Try to open Chrome
        console.log('Testing app launch - Chrome...');
        try {
            const chromeResult = await actionController.openApplication('chrome');
            console.log('Chrome result:', chromeResult);
        } catch (error) {
            console.log('Chrome failed:', error.message);
        }
        console.log('');
        
        // Test 8: Get running applications (Windows only)
        if (process.platform === 'win32') {
            console.log('Testing get running applications...');
            try {
                const runningApps = await actionController.getRunningApplications();
                if (runningApps.success) {
                    console.log('Found', runningApps.applications.length, 'running applications');
                    console.log('First 10 apps:', runningApps.applications.slice(0, 10));
                } else {
                    console.log('Failed to get running apps:', runningApps.message);
                }
            } catch (error) {
                console.log('Get running apps failed:', error.message);
            }
        }
        console.log('');
        
        console.log('Action Controller testing completed!');
        console.log('');
        console.log('Tips:');
        console.log('- If apps failed to open, they might not be installed or in PATH');
        console.log('- Web searches should open in your default browser');
        console.log('- Browser automation requires Puppeteer to be properly installed');
        
    } catch (error) {
        console.error('Test failed:', error);
    } finally {
        // Cleanup
        try {
            await actionController.cleanup();
            console.log('Cleanup completed');
        } catch (error) {
            console.log('Cleanup warning:', error.message);
        }
    }
}

// Run the test
testActionController().catch(console.error);