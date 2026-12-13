package com.example.furnarms;

import com.example.furnarms.block.ModBlocks;
import com.example.furnarms.item.ModItems;
import net.minecraft.block.Block;
import net.minecraft.client.renderer.block.model.ModelResourceLocation;
import net.minecraft.item.Item;
import net.minecraft.item.ItemBlock;
import net.minecraftforge.client.event.ModelRegistryEvent;
import net.minecraftforge.client.model.ModelLoader;
import net.minecraftforge.event.RegistryEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.relauncher.Side;
import net.minecraftforge.fml.relauncher.SideOnly;

@Mod.EventBusSubscriber(modid = FurnArms.MODID)
public class RegistryHandler {

    private static Item blockItem(Block b) {
        return new ItemBlock(b).setRegistryName(b.getRegistryName());
    }

    private static Item[] plainItems() {
        return new Item[]{
                ModItems.STEEL_SWORD, ModItems.BATTLE_AXE,
                ModItems.AMMO_556, ModItems.AMMO_792, ModItems.AMMO_50AE,
                ModItems.M4A1, ModItems.KAR98K, ModItems.DEAGLE};
    }

    @SubscribeEvent
    public static void registerBlocks(RegistryEvent.Register<Block> e) {
        e.getRegistry().registerAll(ModBlocks.TABLE, ModBlocks.CHAIR, ModBlocks.LAMP);
    }

    @SubscribeEvent
    public static void registerItems(RegistryEvent.Register<Item> e) {
        e.getRegistry().registerAll(
                blockItem(ModBlocks.TABLE), blockItem(ModBlocks.CHAIR), blockItem(ModBlocks.LAMP));
        e.getRegistry().registerAll(plainItems());
    }

    @SideOnly(Side.CLIENT)
    @SubscribeEvent
    public static void registerModels(ModelRegistryEvent e) {
        java.util.List<Item> all = new java.util.ArrayList<>();
        all.add(Item.getItemFromBlock(ModBlocks.TABLE));
        all.add(Item.getItemFromBlock(ModBlocks.CHAIR));
        all.add(Item.getItemFromBlock(ModBlocks.LAMP));
        java.util.Collections.addAll(all, plainItems());
        for (Item i : all) {
            ModelLoader.setCustomModelResourceLocation(i, 0,
                    new ModelResourceLocation(i.getRegistryName(), "inventory"));
        }
    }
}
