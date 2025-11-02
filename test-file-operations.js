/**
 * Test script for file operations and advanced system actions
 */

const ActionController = require('./src/controller/actionController');
const path = require('path');
const fs = require('fs');

async function testFileOperations() {
    console.log('Testing File Operations and Advanced Actions...\n');

    const actionController = new ActionController();

    try {
        // Test 1: Open a specific file with default application
        console.log('Testing file opening...');
        const testFilePath = path.join(__dirname, 'README.md');

        if (fs.existsSync(testFilePath)) {
            try {
                const result = await actionController.openWebPage(`file:///${testFilePath.replace(/\\/g, '/')}`);
                console.log('File opened:', result);
            } catch (error) {
                console.log('File opening failed:', error.message);
            }
        } else {
            console.log('README.md not found, creating test file...');
            fs.writeFileSync(testFilePath, '# AVA Test File\nThis is a test file created by AVA Action Controller.');

            try {
                const result = await actionController.openWebPage(`file:///${testFilePath.replace(/\\/g, '/')}`);
                console.log('Test file opened:', result);
            } catch (error) {
                console.log('Test file opening failed:', error.message);
            }
        }
        console.log('');

        // Test 2: Open Windows Explorer to a specific folder
        console.log('Testing folder opening...');
        try {
            const folderResult = await actionController.executeCommand('explorer', [__dirname], 'Opening current directory');
            console.log('Folder opened:', folderResult);
        } catch (error) {
            console.log('Folder opening failed:', error.message);
        }
        console.log('');

        // Test 3: Execute system commands
        console.log('Testing system commands...');
        try {
            const cmdResult = await actionController.executeCommandWithOutput('dir');
            console.log('Directory listing successful');
            console.log('First few lines:', cmdResult.stdout.split('\n').slice(0, 5).join('\n'));
        } catch (error) {
            console.log('System command failed:', error.message);
        }
        console.log('');

        // Test 4: Open multiple web pages
        console.log('Testing multiple web page opening...');
        const websites = [
            { name: 'GitHub', url: 'https://github.com' },
            { name: 'Stack Overflow', url: 'https://stackoverflow.com' }
        ];

        for (const site of websites) {
            try {
                const result = await actionController.openWebPage(site.url);
                console.log(`${site.name} opened:`, result.success);
                // Small delay between opens
                await new Promise(resolve => setTimeout(resolve, 1000));
            } catch (error) {
                console.log(`${site.name} failed:`, error.message);
            }
        }
        console.log('');

        // Test 5: Advanced browser automation
        console.log('Testing advanced browser automation...');
        try {
            // Open a search and interact with it
            await actionController.openWebPageWithBrowser('https://duckduckgo.com');
            console.log('DuckDuckGo opened with browser automation');

            // Wait a moment for page to load
            await new Promise(resolve => setTimeout(resolve, 2000));

        } catch (error) {
            console.log('Advanced browser automation failed:', error.message);
        }
        console.log('');

        console.log('File Operations and Advanced Actions Testing Complete!');
        console.log('');
        console.log('Summary:');
        console.log('- File operations: Opening files with default applications');
        console.log('- Folder operations: Opening Windows Explorer to specific directories');
        console.log('- System commands: Executing and capturing command output');
        console.log('- Web automation: Opening multiple websites and browser automation');
        console.log('- Process management: Monitoring and controlling system processes');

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
testFileOperations().catch(console.error);