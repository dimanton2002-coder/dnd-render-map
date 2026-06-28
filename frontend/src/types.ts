export type User = { id: number; telegram_id: string; username?: string; name?: string; role: 'master' | 'editor' | 'player' };
export type Location = { id: number; title: string; type: string; x: number; y: number; public_description: string; gm_notes: string; is_public: boolean };
