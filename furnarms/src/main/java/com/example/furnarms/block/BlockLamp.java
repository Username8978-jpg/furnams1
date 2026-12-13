package com.example.furnarms.block;

import com.example.furnarms.FurnArms;
import net.minecraft.block.Block;
import net.minecraft.block.SoundType;
import net.minecraft.block.material.Material;
import net.minecraft.block.state.BlockFaceShape;
import net.minecraft.block.state.IBlockState;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.IBlockAccess;

public class BlockLamp extends Block {
    private static final AxisAlignedBB SHAPE = new AxisAlignedBB(0.25, 0, 0.25, 0.75, 1, 0.75);

    public BlockLamp() {
        super(Material.WOOD);
        setRegistryName(FurnArms.MODID, "lamp");
        setUnlocalizedName(FurnArms.MODID + ".lamp");
        setHardness(1.0F);
        setSoundType(SoundType.WOOD);
        setLightLevel(1.0F);
        setCreativeTab(FurnArms.TAB);
    }

    @Override public boolean isOpaqueCube(IBlockState s) { return false; }
    @Override public boolean isFullCube(IBlockState s) { return false; }

    @Override
    public AxisAlignedBB getBoundingBox(IBlockState s, IBlockAccess w, BlockPos p) { return SHAPE; }

    @Override
    public BlockFaceShape getBlockFaceShape(IBlockAccess w, IBlockState s, BlockPos p, EnumFacing f) {
        return BlockFaceShape.UNDEFINED;
    }
}
