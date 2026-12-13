package com.example.furnarms;

import net.minecraftforge.client.model.obj.OBJLoader;

/** Вызывается только на клиенте. */
public class ClientInit {
    public static void init() {
        OBJLoader.INSTANCE.addDomain(FurnArms.MODID);
    }
}
