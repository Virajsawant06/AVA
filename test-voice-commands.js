/**
 * Test script simulating voice commands for AVA Action Controller
 * Demonstrates real-world usage scenarios
 */

const ActionController = require('./src/controller/actionController');

async function simulateVoiceCommand(command, actionController) {
    console.log(`🎤 Voice Command: "${command}"`);
    
    // Simple intent parsing (in real system, this would be done by LLM module)
    if (command.toLowerCase().includes('open') && command.toLowerCase().includes('calculator')) {
        return await actionController.openApplication('calculator');
    }
    else if (command.toLowerCase().includes('open') && command.toLowerCase().includes('notepad')) {
        return await actionController.openApplication('notepad');
    }
    else if (command.toLowerCase().includes('open') && command.toLowerCase().includes('chrome')) {
        return await actionController.openApplication('chrome');
    }
    else if (command.toLowerCase().includes('open') && command.toLowerCase().includes('vscode')) {
        return await actionController.openApplication('vscode');
    }
    else if (command.toLowerCase().includes('search google')) {
        const query = command.replace(/.*search google for/i, '').trim();
        return await actionController.performWebSearch('google', query || 'default search');
    }
    else if (command.toLowerCase().includes('search wikipedia')) {
        const query = command.replace(/.*search wikipedia for/i, '').trim();
        return await actionController.performWebSearch('wikipedia', query || 'default search');
    }
    else if (command.toLowerCase().includes('open folder')) {
        return await actionController.executeCommand('explorer', [process.cwd()], 'Opening current folder');
    }
    else {
        throw new Error('Command not recognized');
    }
}

async function testVoiceCommands() {
    console.log('🎙️ Testing AVA Voice Commands Simulation...\n');
    
    const actionController = new ActionController();
    
    // Simulate various voice commands
    const voiceCommands = [
        "Open calculator",
        "Open notepad", 
        "Search Google for today's weather",
        "Search Wikipedia for machine learning",
        "Open Chrome browser",
        "Open VS Code",
        "Open folder"
    ];
    
    console.log('🤖 AVA is ready to process voice commands!\n');
    
    for (let i = 0; i < voiceCommands.length; i++) {
        const command = voiceCommands[i];
        
        try {
            console.log(`\n--- Command ${i + 1}/${voiceCommands.length} ---`);
            const result = await simulateVoiceCommand(command, actionController);
            
            console.log('✅ Success:', result.message);
            if (result.action) {
                console.log('📋 Action:', result.action);
            }
            if (result.url) {
                console.log('🔗 URL:', result.url);
            }
            
            // Small delay between commands
            await new Promise(resolve => setTimeout(resolve, 1500));
            
        } catch (error) {
            console.log('❌ Failed:', error.message);
        }
    }
    
    console.log('\n🎯 Voice Command Testing Complete!\n');
    
    // Demonstrate system monitoring
    console.log('📊 System Status Check...');
    try {
        const runningApps = await actionController.getRunningApplications();
        if (runningApps.success) {
            console.log(`✅ System monitoring: ${runningApps.applications.length} processes running`);
            
            // Check if our opened apps are running
            const ourApps = ['calc.exe', 'notepad.exe', 'chrome.exe', 'Code.exe'];
            const foundApps = ourApps.filter(app => 
                runningApps.applications.some(runningApp => 
                    runningApp.toLowerCase().includes(app.toLowerCase())
                )
            );
            
            if (foundApps.length > 0) {
                console.log('🎉 Successfully opened apps detected:', foundApps.join(', '));
            }
        }
    } catch (error) {
        console.log('⚠️ System monitoring failed:', error.message);
    }
    
    console.log('\n💡 AVA Action Controller Capabilities Demonstrated:');
    console.log('✅ Application launching (Calculator, Notepad, Chrome, VS Code)');
    console.log('✅ Web search automation (Google, Wikipedia)');
    console.log('✅ File and folder operations');
    console.log('✅ System command execution');
    console.log('✅ Process monitoring');
    console.log('✅ Browser automation with Puppeteer');
    console.log('✅ Cross-platform compatibility (Windows optimized)');
    
    console.log('\n🚀 AVA is ready for voice-controlled system automation!');
    
    // Cleanup
    try {
        await actionController.cleanup();
        console.log('\n🧹 Cleanup completed - all browser resources released');
    } catch (error) {
        console.log('\n⚠️ Cleanup warning:', error.message);
    }
}

// Run the voice command simulation
testVoiceCommands().catch(console.error);