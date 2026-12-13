package com.example.furnarms;

import com.example.furnarms.block.ModBlocks;
import net.minecraft.creativetab.CreativeTabs;
import net.minecraft.item.ItemStack;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.event.FMLPreInitializationEvent;

@Mod(modid = FurnArms.MODID, name = "Furniture & Arms", version = "0.1.0", acceptedMinecraftVersions = "[1.12.2]")
public class FurnArms {
    public static final String MODID = "furnarms";

    public static final CreativeTabs TAB = new CreativeTabs("furnarms") {
        @Override
        public ItemStack createIcon() {
            return new ItemStack(ModBlocks.CHAIR);
        }
    };

    @Mod.EventHandler
    public void preInit(FMLPreInitializationEvent e) {
        if (e.getSide().isClient()) {
            ClientInit.init(); // разрешаем загрузку .obj моделей из assets/furnarms
        }
    }
}
