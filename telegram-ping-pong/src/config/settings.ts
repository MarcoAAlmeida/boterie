export const DEFAULT_MESSAGE_DELAY = 10000; // 10 seconds
export const DEFAULT_SCENE_TIMEOUT = 300000; // 5 minutes

export function getSettings(env: { MESSAGE_DELAY?: string; SCENE_TIMEOUT?: string }) {
    return {
        messageDelay: parseInt(env.MESSAGE_DELAY || String(DEFAULT_MESSAGE_DELAY)),
        sceneTimeout: parseInt(env.SCENE_TIMEOUT || String(DEFAULT_SCENE_TIMEOUT))
    };
}
